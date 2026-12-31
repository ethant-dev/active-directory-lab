# Active Directory home lab · Samba

**Can a user open the team handbook after approval, and does access end when approval is withdrawn?** This lab tests that sequence with real SMB sessions against a Samba Active Directory domain controller.

**[Control review and open risks](REVIEW.md)** · [Access ticket](TICKET.md) · [Python access test](access_test.py) · [Directory checks](verify.sh) · [Provisioning script](provision.sh)

**A connected reader still saw new edits 30 seconds after removal in both runs.** All four new connection attempts after removal were denied. [Read the results](RETEST.md).

The [original six reads](EVIDENCE.md) checked new connections across two boots. A [second experiment](RETEST.md) keeps one SMB connection open, changes the file after removal and compares the result with a fresh connection. It also tests an overwrite on a disposable copy.

| Component | Lab configuration |
| --- | --- |
| Host and guest | QEMU with one Debian 12 guest, 2 vCPUs and 2 GiB RAM |
| Directory | Samba 4.17.12, dc1.lab.example.test, internal DNS |
| Identity | Training OU, group HandbookReaders, fictional users alex.lab and sam.lab |
| Resource | Read-only handbook share limited to HandbookReaders |
| Isolation | Restricted QEMU user networking after package installation, no forwarded ports |

The SMB client runs inside the same VM as the domain controller. This exercises directory membership and share authorization. Windows Server, a domain-joined Windows client, Group Policy and multi-DC replication are outside the scope of this build.

## Reproduce in a disposable VM

Use a fresh Debian 12 guest named dc1 with systemd and the default QEMU user-network address 10.0.2.15. Run the following as root **inside the guest only**. Provisioning replaces guest hostname mappings, Samba, Kerberos and DNS configuration. Start with a clean snapshot and keep the VM off bridged networks.

1. Copy the two shell scripts and both Python files into the guest. Install the dependencies while package access is available.

~~~sh
apt-get update
apt-get install samba-ad-dc samba-ad-provision samba-dsdb-modules samba-vfs-modules winbind smbclient dnsutils krb5-user
~~~

2. Shut down and boot with restricted QEMU networking using the option below. Retain the same address and use the local console.

~~~text
-nic user,model=virtio-net-pci,restrict=on
~~~

3. Provision once. Run the checks again after restarting the VM.

~~~sh
bash provision.sh
bash verify.sh
python3 access_test.py
bash verify.sh
~~~

The provisioning script generates random passwords. Administration uses the guest console. The Python test rotates the dedicated access.check password and briefly enables that account. It uses a private temporary credentials file under /run, then disables the account. Run one test at a time. If interrupted, verify that access.check is disabled and absent from HandbookReaders.

## Repeat the connected-reader test

On the same isolated guest, run the [follow-up](session_test.py) as root after provisioning. Allow at least 30 seconds per run. Leave the lab idle while it runs.

~~~sh
python3 -u session_test.py
bash verify.sh
~~~

The test starts only with the dedicated account disabled and outside the reader group. It rotates that account's password and checks denial before granting access. While connected, it reads a disposable copy and tries to overwrite it. After removing the grant it keeps the account enabled for both rounds so a disabled account cannot explain the fresh connection failures. The script disables the account and removes the copy on exit. After an interruption, check group membership, account status and any leftover probe file before rerunning.

The existing connection can return either a matching read or an explicit access denial. A successful exit means the experiment completed. Read the result to decide whether the control worked. A missing file, failed login or wrong bytes stop the test.

## Practice a support request

Compare Alex and Sam before making changes. For the fictional approved request, add Sam to the reader group, confirm membership and then reverse the change.

~~~sh
samba-tool group listmembers HandbookReaders
samba-tool group addmembers HandbookReaders sam.lab
samba-tool group listmembers HandbookReaders
samba-tool group removemembers HandbookReaders sam.lab
samba-tool group listmembers HandbookReaders
~~~

Listing members verifies the directory change. Use the Python tests with their dedicated account to verify actual file retrieval. The original test uses fresh connections and the follow-up keeps one open for comparison.

Built and tested with OpenAI Codex. Only scripts, documentation and selected test results are published. The VM and its directory database stay local.
