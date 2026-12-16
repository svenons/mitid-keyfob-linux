#!/bin/sh
# Install: sudo sh install.sh    Remove: sudo systemctl disable --now mitid-ble-bridge
set -e
cd "$(dirname "$0")"
install -m 0755 mitid-ble-bridge /usr/local/sbin/mitid-ble-bridge
install -m 0644 mitid-ble-bridge.service /etc/systemd/system/mitid-ble-bridge.service
systemctl daemon-reload
systemctl enable --now mitid-ble-bridge
sleep 2
systemctl --no-pager status mitid-ble-bridge | head -12
