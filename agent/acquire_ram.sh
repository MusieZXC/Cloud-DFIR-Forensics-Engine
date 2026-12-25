#!/usr/bin/env bash
# agent/acquire_ram.sh - Remote AVML Volatile RAM Acquisition Script
set -euo pipefail

BUCKET_NAME="${1:-dfir-forensics-evidence-vault}"
INSTANCE_ID=$(curl -sf http://169.254.169.254/latest/meta-data/instance-id || hostname)
TIMESTAMP=$(date -u +%Y%m%d_%H%M%SZ)
RAM_OUTPUT_FILE="/tmp/${INSTANCE_ID}_${TIMESTAMP}_ram.lime"
HASH_OUTPUT_FILE="${RAM_OUTPUT_FILE}.sha256"
S3_PREFIX="memory_dumps/${INSTANCE_ID}/${TIMESTAMP}"

echo "[*] Initializing Volatile Memory Acquisition for Target: ${INSTANCE_ID}"

# Download AVML binary if not present
if [ ! -f ./avml ]; then
  echo "[*] Downloading AVML static binary..."
  curl -sL https://github.com/microsoft/avml/releases/download/v0.14.0/avml -o ./avml
  chmod +x ./avml
fi

echo "[*] Acquiring volatile RAM via AVML (compressed)..."
./avml --compress "${RAM_OUTPUT_FILE}"

echo "[*] Computing SHA-256 checksum for forensic verification..."
sha256sum "${RAM_OUTPUT_FILE}" > "${HASH_OUTPUT_FILE}"
HASH_VAL=$(cat "${HASH_OUTPUT_FILE}" | awk '{print $1}')
echo "[+] SHA-256 Digest: ${HASH_VAL}"

echo "[*] Streaming memory image directly to AWS S3 Evidence Vault..."
aws s3 cp "${RAM_OUTPUT_FILE}" "s3://${BUCKET_NAME}/${S3_PREFIX}/memory.lime" \
  --metadata "sha256=${HASH_VAL},instance_id=${INSTANCE_ID}" \
  --sse aws:kms

aws s3 cp "${HASH_OUTPUT_FILE}" "s3://${BUCKET_NAME}/${S3_PREFIX}/memory.lime.sha256"

echo "[*] Cleaning up local volatile RAM dump artifacts..."
rm -f "${RAM_OUTPUT_FILE}" "${HASH_OUTPUT_FILE}" ./avml

echo "[+] Acquisition pipeline complete. Evidence secured in S3."
