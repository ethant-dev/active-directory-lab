#!/usr/bin/python3
"""Compare an existing SMB connection with a new one on the isolated training DC."""
import os
import secrets
import socket
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, sleep

from samba import NTSTATUSError, credentials
from samba.auth import system_session
from samba.ntstatus import NT_STATUS_ACCESS_DENIED
from samba.param import LoadParm
from samba.samdb import SamDB
from samba.samba3 import libsmb_samba_internal as libsmb
from samba.samba3 import param as s3param

ACCOUNT = "access.check"
GROUP = "HandbookReaders"
ROOT = Path("/srv/handbook")
SELECTOR = f"(sAMAccountName={ACCOUNT})"


def account_state(db):
    user, = db.search(expression=SELECTOR, attrs=["userAccountControl", "memberOf"])
    disabled = bool(int(user["userAccountControl"][0]) & 2)
    member = any(str(dn).lower().startswith(f"cn={GROUP.lower()},")
                 for dn in user.get("memberOf", []))
    return disabled, member


def expect_denial(operation):
    try:
        operation()
    except NTSTATUSError as exc:
        if exc.args[0] != NT_STATUS_ACCESS_DENIED:
            raise
    else:
        raise RuntimeError("Expected NT_STATUS_ACCESS_DENIED, operation succeeded")


def run_test(db, connect, probe):
    original = (ROOT / "welcome.txt").read_bytes()
    probe.write_bytes(original)
    probe.chmod(0o644)
    db.enable_account(SELECTOR)
    expect_denial(connect)
    print("Before grant: new connection denied")
    db.add_remove_group_members(GROUP, [ACCOUNT], add_members_operation=True)
    held = connect()
    if held.loadfile(probe.name) != original:
        raise RuntimeError("Authorized read did not match the disposable copy")
    print("While authorized: matching read")
    expect_denial(lambda: held.savefile(probe.name, b"disposable write test"))
    if probe.read_bytes() != original:
        raise RuntimeError("Disposable copy changed despite denial")
    print("Reader overwrite: NT_STATUS_ACCESS_DENIED, copy unchanged")

    db.add_remove_group_members(GROUP, [ACCOUNT], add_members_operation=False)
    start = monotonic()
    print("Removal completed:", datetime.now(timezone.utc).isoformat(timespec="milliseconds"))
    if account_state(db) != (False, False):
        raise RuntimeError("Expected an enabled nonmember")
    for delay in (0, 30):
        sleep(max(0, delay - (monotonic() - start)))
        # A new marker on each pass rules out a previously downloaded copy.
        changed = original + secrets.token_hex(16).encode()
        probe.write_bytes(changed)
        try:
            content = held.loadfile(probe.name)
        except NTSTATUSError as exc:
            if exc.args[0] != NT_STATUS_ACCESS_DENIED:
                raise
            outcome = "NT_STATUS_ACCESS_DENIED"
        else:
            if content != changed:
                raise RuntimeError("Read did not match the new server-side marker")
            outcome = "read updated bytes"
        print(f"Existing connection at +{monotonic() - start:.3f}s: {outcome}")
        expect_denial(connect)
        print(f"Fresh connection at +{monotonic() - start:.3f}s: NT_STATUS_ACCESS_DENIED")
    if (ROOT / "welcome.txt").read_bytes() != original:
        raise RuntimeError("Handbook contents changed during the exercise")


def main():
    lp = LoadParm()
    lp.load_default()
    if (os.geteuid() != 0 or lp.get("realm") != "LAB.EXAMPLE.TEST"
            or socket.gethostname().split(".")[0] != "dc1"
            or lp.get("path", "handbook") != str(ROOT)):
        raise SystemExit("Use the isolated dc1 training VM only.")
    db = SamDB(session_info=system_session(), lp=lp)
    if account_state(db) != (True, False):
        raise SystemExit("Start with access.check disabled and outside HandbookReaders.")
    client = s3param.get_context()
    client.load(lp.configfile)
    password = "Aa7!" + secrets.token_urlsafe(24)

    def connect():
        identity = credentials.Credentials()
        identity.guess(lp)
        identity.set_username(ACCOUNT)
        identity.set_domain("LAB")
        identity.set_password(password)
        return libsmb.Conn("dc1.lab.example.test", "handbook", lp=client, creds=identity)

    db.setpassword(SELECTOR, password)
    with tempfile.NamedTemporaryFile(dir=ROOT, prefix="probe-", suffix=".txt") as copy:
        try:
            run_test(db, connect, Path(copy.name))
        finally:
            try:
                db.disable_account(SELECTOR)
            finally:
                if account_state(db)[1]:
                    db.add_remove_group_members(GROUP, [ACCOUNT], add_members_operation=False)
    if account_state(db) != (True, False) or Path(copy.name).exists():
        raise RuntimeError("Check account and probe cleanup")
    print("Cleanup: disabled, outside group, disposable copy removed")


if __name__ == "__main__":
    main()
