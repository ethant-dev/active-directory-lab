# Access control review · Team handbook

**Decision** — The lab enforced group membership for new connections in both test runs. Keep the group rule. Leave the question of existing sessions open until a separate test measures when access ends.

This is a sample system security plan entry and evidence review for a training environment. The request and staff roles are fictional. The test results came from the running lab.

## System security plan excerpt

| Field | Documented response |
| --- | --- |
| Boundary | One Debian VM running Samba AD, DNS, an SMB share and the test client. The handbook contains synthetic text. |
| Risk | A former team member could keep reading material after a temporary assignment ends. |
| Objective | Only members of HandbookReaders should be able to retrieve the handbook using a new connection. |
| Implementation | The [share configuration](provision.sh) limits access to the group and marks the share read-only. The [test](access_test.py) compares downloaded bytes to the source. |
| Responsibilities | The handbook owner approves purpose and end date. Support changes membership and records the result. A reviewer checks the evidence and tracks gaps. |
| Proposed review schedule | Review membership at the assignment end date and monthly. Repeat the technical test after permission changes. |
| Evidence boundary | The lab tests technical enforcement. It does not implement an approval workflow, scheduled expiration or an enterprise GRC platform. |

## Results from two separate boots

Both runs used the same test account, file and VM. Each attempt opened a new connection. The [selected console output](EVIDENCE.md) records the observations.

| Measure | First boot | Repeat boot | Interpretation |
| --- | --- | --- | --- |
| Reads blocked before grant | 1/1 | 1/1 | Both returned access denied. |
| Matching downloads while authorized | 1/1 | 1/1 | Both files matched the source. |
| Reads blocked after removal | 1/1 | 1/1 | Both new connections were denied. |
| Directory errors after the test | 0 | 0 | The directory checker reported no errors. |

**Six of six read attempts matched expectations.** Each attempt counts once. Only two attempts tested revocation. This sample cannot establish a production failure rate or a maximum revocation time.

## Follow-up register

| Question | Status | Owner and next evidence |
| --- | --- | --- |
| Did cleanup leave stale directory references? | Resolved in the lab | Support replaced disposable users with a dedicated test identity. Both post-test checks were clean. See the [incident notes](TICKET.md#troubleshooting-during-the-build). |
| Can an existing session still read after removal? | Open | Lab operator to compare an already connected session with a new one before claiming immediate revocation. Record removal time and each read result. |
| Can a reader modify files? | Configuration reviewed, behavior untested | Lab operator to test writing a disposable file and verify the original remains unchanged before claiming write protection was tested. |
| Was the request approved and removed on time? | Simulated | In a real review, obtain the approval record, due date and removal timestamp from the ticket owner. |

## Guidance for staff

**Requesting temporary access.** Tell the help desk which handbook you need, why you need it, who can approve it and when the assignment ends. Never include your password. If access continues after the end date, stop using the resource and report when you noticed it.

**Reviewing a request.** A manager asks for the same access as another employee. Ask which resources the assignment requires. Copying all of a colleague’s groups can grant unrelated permissions. Record the approved group and end date, then verify removal with a new connection.
