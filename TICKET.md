# Access request · Team handbook

**Simulated ticket** — A new team member needs read access to the handbook for a short assignment. The resource owner approved read access only. Revoke it at the end of the assignment.

## Decision

Use the existing HandbookReaders group. Adding an individual exception to the share would create a second place to check during offboarding. Leave the share read-only.

## Evidence from the lab

The test used a separate account, access.check, to avoid changing the practice users. Every row represents a new SMB session against the same share.

| Stage | Expected | Observed |
| --- | --- | --- |
| Before approval | Denied | NT_STATUS_ACCESS_DENIED |
| After adding group membership | Read succeeds | Download matched the source file byte for byte |
| After removing membership | Denied | NT_STATUS_ACCESS_DENIED |

A failed login or missing file would also prevent a download. The [test](access_test.py) specifically checks for access denied and fails on other errors. It checks reads only.

## Troubleshooting during the build

The first test created and deleted a user on every run. A later directory check flagged deleted user references on the group even though the SMB results were correct. The test now reuses a dedicated account, rotates its password and disables it after the exercise. After clearing the old references in the disposable guest, two consecutive runs passed.

Selected output from the guest after those runs follows. The object count varies with directory history.

~~~text
PASS: nonmember received NT_STATUS_ACCESS_DENIED
PASS: member downloaded matching file
PASS: nonmember received NT_STATUS_ACCESS_DENIED
Test account disabled

0 100 389 dc1.lab.example.test.
0 100 88 dc1.lab.example.test.
Checked 3694 objects (0 errors)
Directory checks passed
~~~

## Handoff

Membership was granted and withdrawn as requested. Fresh connections were denied. The [follow-up](RETEST.md) confirmed that the existing connection could still read a new edit at 30 seconds. The test account was disabled after the checks.

**Update for the requester**

> We removed the group membership and verified that a new connection was blocked. An existing connection could still read the handbook in our lab. We’ve asked file services to verify when that access ends before closing the request.
