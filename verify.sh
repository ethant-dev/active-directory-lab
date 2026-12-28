#!/bin/bash
set -euo pipefail
[[ $EUID == 0 && $(hostname -s) == dc1 ]]
systemctl is-active --quiet samba-ad-dc
dig +short @127.0.0.1 _ldap._tcp.lab.example.test SRV | grep -Fi '389 dc1.lab.example.test.'
dig +short @127.0.0.1 _kerberos._udp.lab.example.test SRV | grep -Fi '88 dc1.lab.example.test.'
samba-tool group listmembers HandbookReaders | grep -Fx alex.lab
samba-tool dbcheck --cross-ncs
echo 'Directory checks passed'
