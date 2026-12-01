#!/bin/bash
# Probe Veeder-Root ATG on port 10001
# Usage: ./atg-probe.sh <ip>

HOST=${1:-}
if [ -z "$HOST" ]; then
    echo "Usage: $0 <ip>"
    exit 1
fi

echo "[*] Probing $HOST:10001..."
for cmd in I20100 I20200 I20300 I20400 S05100 S50100; do
    echo "[+] Command: $cmd"
    echo -e "\x01${cmd}\x03" | nc -q 2 "$HOST" 10001 2 | head -20
    echo "---"
done
