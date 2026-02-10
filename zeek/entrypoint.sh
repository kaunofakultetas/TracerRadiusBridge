#!/bin/bash
set -e

##############################################################
# Zeek container entrypoint
# - Configures sniffing interface from environment variable
# - Starts zeekctl for packet capture and log rotation
# - Runs background cleanup loop for old log files
##############################################################

SNIFF_INTERFACE=${SNIFF_INTERFACE:-eth1}
LOG_RETENTION_DAYS=${LOG_RETENTION_DAYS:-30}
ZEEK_LOG_PATH=${ZEEK_LOG_PATH:-/nsm/zeek/logs}

echo "[*] TracerRadiusBridge Zeek starting..."
echo "[*] Sniffing interface: ${SNIFF_INTERFACE}"
echo "[*] Log retention: ${LOG_RETENTION_DAYS} days"
echo "[*] Log path: ${ZEEK_LOG_PATH}"

# -----------------------------------------------
# Configure the sniffing interface in node.cfg
# -----------------------------------------------
sed -i "s|interface=.*|interface=${SNIFF_INTERFACE}|" /usr/local/zeek/etc/node.cfg

# -----------------------------------------------
# Ensure log directory exists
# -----------------------------------------------
mkdir -p "${ZEEK_LOG_PATH}"

# -----------------------------------------------
# Deploy Zeek (install + start via zeekctl)
# -----------------------------------------------
echo "[*] Deploying Zeek..."
zeekctl deploy
echo "[*] Zeek deployed successfully"

# -----------------------------------------------
# Background log cleanup loop
# Removes rotated .gz logs and empty dirs older
# than LOG_RETENTION_DAYS. Runs once per day.
# -----------------------------------------------
(
    echo "[*] Cleanup loop started (retention: ${LOG_RETENTION_DAYS} days)"
    while true; do
        sleep 86400  # 24 hours
        echo "[$(date)] Running log cleanup..."
        find "${ZEEK_LOG_PATH}" -type f -name "*.log.gz" -mtime +${LOG_RETENTION_DAYS} -delete 2>/dev/null || true
        find "${ZEEK_LOG_PATH}" -type d -empty -mtime +1 -delete 2>/dev/null || true
        echo "[$(date)] Cleanup completed"
    done
) &

# -----------------------------------------------
# Main loop: zeekctl cron checks and restarts
# Zeek if it crashes, and handles log rotation.
# Also removes any non-radius files that zeekctl
# generates (conn-summary, loaded_scripts, stats, etc.)
# -----------------------------------------------
echo "[*] Entering zeekctl maintenance loop..."
while true; do
    sleep 300  # Check every 5 minutes
    zeekctl cron 2>&1 || echo "[!] zeekctl cron returned an error"
    find "${ZEEK_LOG_PATH}" -type f ! -name "radius*" ! -name ".state" -delete 2>/dev/null || true
done
