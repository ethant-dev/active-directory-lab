#!/bin/bash
# Only for a fresh, isolated Debian 12 guest named dc1.
set -euo pipefail
[[ $EUID == 0 && $(hostname -s) == dc1 && ! -e /var/lib/samba/private/sam.ldb ]]
ip -4 addr show | grep -q '10.0.2.15/'
systemctl disable --now smbd nmbd winbind
mv /etc/samba/smb.conf /etc/samba/smb.conf.before-lab
printf '127.0.0.1 localhost\n10.0.2.15 dc1.lab.example.test dc1\n::1 localhost\n' >/etc/hosts
# Samba generates a random Administrator password. Keep it out of console logs.
if ! samba-tool domain provision --realm=LAB.EXAMPLE.TEST --domain=LAB --server-role=dc --dns-backend=SAMBA_INTERNAL --host-ip=10.0.2.15 --use-rfc2307 >/dev/null 2>&1; then
    echo "Provisioning failed. Check the guest prerequisites." >&2
    exit 1
fi
cp /var/lib/samba/private/krb5.conf /etc/krb5.conf
install -d -m 0755 /srv/handbook
echo 'Lab handbook: report printer issues to the help desk.' >/srv/handbook/welcome.txt
cat >>/etc/samba/smb.conf <<'SHARE'

[handbook]
    path = /srv/handbook
    read only = yes
    valid users = @"LAB\HandbookReaders"
SHARE
systemctl disable --now systemd-resolved 2>/dev/null || true
if [[ -L /etc/resolv.conf ]]; then unlink /etc/resolv.conf; fi
printf 'search lab.example.test\nnameserver 127.0.0.1\n' >/etc/resolv.conf
systemctl unmask samba-ad-dc
systemctl enable --now samba-ad-dc
samba-tool ou create 'OU=Training'
samba-tool group add HandbookReaders --groupou='OU=Training'
for account in alex.lab sam.lab access.check; do
    samba-tool user create "$account" --random-password --userou='OU=Training'
done
samba-tool user disable access.check
samba-tool group addmembers HandbookReaders alex.lab
echo DIRECTORY-READY
