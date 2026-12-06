#!/usr/bin/env bash
# fail2ban for SSH + nightly backups (systemd timer). Run as root.
set -euo pipefail
apt-get install -y -qq fail2ban
cat > /etc/fail2ban/jail.local <<J
[DEFAULT]
bantime = 1h
findtime = 10m
maxretry = 5
backend = systemd
[sshd]
enabled = true
J
systemctl enable --now fail2ban
install -m 700 "$(dirname "$0")/hermes-backup.sh" /usr/local/bin/hermes-backup.sh
mkdir -p /root/backups && chmod 700 /root/backups
cat > /etc/systemd/system/hermes-backup.service <<S
[Unit]
Description=Nightly backup of Hermes agents
[Service]
Type=oneshot
ExecStart=/usr/local/bin/hermes-backup.sh
S
cat > /etc/systemd/system/hermes-backup.timer <<T
[Unit]
Description=Run Hermes backup nightly
[Timer]
OnCalendar=*-*-* 03:30:00
Persistent=true
[Install]
WantedBy=timers.target
T
systemctl daemon-reload && systemctl enable --now hermes-backup.timer
