#!/bin/sh
set -eu
: "${SFTP_PASSWORD:?set SFTP_PASSWORD in .env}"
echo "itk:$SFTP_PASSWORD" | chpasswd
chown -R itk /home/itk/indir /home/itk/outdir /home/itk/logdir
exec /usr/sbin/sshd -D -e -o PasswordAuthentication=yes -o PermitRootLogin=no \
  -o AllowUsers=itk -o AllowTcpForwarding=no -o X11Forwarding=no \
  -o 'ForceCommand=internal-sftp' -o 'Subsystem=sftp internal-sftp'
