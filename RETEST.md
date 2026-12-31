# Can a connected reader still see a new edit?

The [original test](EVIDENCE.md) opened a new connection for every download. That left a practical question for offboarding. What if someone already had the share connected when their assignment ended?

## Setup

On December 31, 2026, the [provisioning script](provision.sh) built a fresh Debian 12 guest with Samba 4.17.12 and restricted QEMU networking. The [follow-up test](session_test.py) ran twice on the same boot. Each run used a new password for the same dedicated lab account. All content was synthetic.

1. Confirm a new connection fails before granting membership. Add the account to HandbookReaders and read a disposable copy over SMB.
2. Attempt to overwrite the copy as the reader. Require an explicit access denial and compare the bytes locally.
3. Remove the membership. Confirm the account is still enabled and out of the group. Keep the existing SMB connection open.
4. Change the copy locally on the server, then read it over the existing connection. Start another connection with the same account. Repeat at 30 seconds with a different marker.

Each marker is generated after removal. A cached copy of the earlier file cannot match it. Each read opens the file again. Keeping a file handle open throughout would be a different experiment.

## Selected console output

Times are measured from the return of the group removal call using the guest's monotonic clock. They show when each operation completed. The attempts were sequential.

### Run 1

~~~text
Before grant: new connection denied
While authorized: matching read
Reader overwrite: NT_STATUS_ACCESS_DENIED, copy unchanged
Removal completed: 2026-12-31T22:00:38.892+00:00
Existing connection at +0.018s: read updated bytes
Fresh connection at +0.298s: NT_STATUS_ACCESS_DENIED
Existing connection at +30.023s: read updated bytes
Fresh connection at +30.302s: NT_STATUS_ACCESS_DENIED
Cleanup: disabled, outside group, disposable copy removed
~~~

### Run 2

~~~text
Before grant: new connection denied
While authorized: matching read
Reader overwrite: NT_STATUS_ACCESS_DENIED, copy unchanged
Removal completed: 2026-12-31T22:01:13.763+00:00
Existing connection at +0.023s: read updated bytes
Fresh connection at +0.345s: NT_STATUS_ACCESS_DENIED
Existing connection at +30.043s: read updated bytes
Fresh connection at +30.367s: NT_STATUS_ACCESS_DENIED
Cleanup: disabled, outside group, disposable copy removed
~~~

### Cleanup after both runs

The [directory checks](verify.sh) passed. The account was disabled, only the baseline reader remained in the group and only the original file remained in the share.

~~~text
Checked 3692 objects (0 errors)
Directory checks passed

samba-tool user show access.check | grep userAccountControl
userAccountControl: 514
samba-tool group listmembers HandbookReaders
alex.lab
ls /srv/handbook
welcome.txt
~~~

## Support decision

Keep the revocation issue open. Both connected readers saw a new edit at the 30-second check. All four fresh connection attempts after removal were denied. Ask the owner how quickly access needs to end and involve file services before promising a cutoff. A longer test would be needed to establish when access expires.

The two denied overwrites support a narrower conclusion. In this setup the reader could not overwrite the disposable copy. The share and the underlying filesystem both restrict writes. The experiment does not isolate which layer intervened or cover rename, deletion or every other operation.

[Control review](REVIEW.md) · [Reproduction steps](README.md#repeat-the-connected-reader-test) · [Remediation tracker](https://github.com/ethant-dev/oscal-remediation)
