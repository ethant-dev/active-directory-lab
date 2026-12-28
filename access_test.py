#!/usr/bin/python3
"""Exercise fresh SMB sessions with a dedicated lab account."""
import os
import secrets
import subprocess
import tempfile
from pathlib import Path

from samba.auth import system_session
from samba.param import LoadParm
from samba.samdb import SamDB


def main():
    lp = LoadParm()
    lp.load_default()
    if os.geteuid() != 0 or lp.get("realm") != "LAB.EXAMPLE.TEST":
        raise SystemExit("Run only on the training DC as root.")
    db = SamDB(session_info=system_session(), lp=lp)
    group = "HandbookReaders"
    account = "access.check"
    selector = f"(sAMAccountName={account})"
    password = "Aa7!" + secrets.token_urlsafe(24)
    with tempfile.TemporaryDirectory(dir="/run") as folder:
        auth = Path(folder, "auth")
        auth.touch(mode=0o600)
        auth.write_text(f"username = {account}\ndomain = LAB\npassword = {password}\n")
        target = Path(folder, "welcome.txt")

        def check(allowed):
            target.unlink(missing_ok=True)
            run = subprocess.run(
                ["smbclient", "//dc1.lab.example.test/handbook", "-A", str(auth),
                 "-c", f"get welcome.txt {target}"],
                text=True, capture_output=True, timeout=15,
            )
            if allowed:
                run.check_returncode()
                if target.read_bytes() != Path("/srv/handbook/welcome.txt").read_bytes():
                    raise RuntimeError("File contents differ")
                print("PASS: member downloaded matching file")
            elif (run.returncode == 0 or target.exists()
                  or "NT_STATUS_ACCESS_DENIED" not in run.stdout + run.stderr):
                raise RuntimeError("Expected access denied at share connection")
            else:
                print("PASS: nonmember received NT_STATUS_ACCESS_DENIED")

        db.setpassword(selector, password)
        granted = False
        try:
            db.enable_account(selector)
            check(False)
            db.add_remove_group_members(group, [account], add_members_operation=True)
            granted = True
            check(True)
            db.add_remove_group_members(group, [account], add_members_operation=False)
            granted = False
            check(False)
        finally:
            db.disable_account(selector)
            if granted:
                db.add_remove_group_members(group, [account], add_members_operation=False)
            print("Test account disabled")


if __name__ == "__main__":
    main()
