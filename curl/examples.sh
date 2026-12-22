#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BEATAPI_BASE_URL:-https://direct.beatapi.io}"
MODEL="${CLAUDE_MODEL:-claude-opus-5-6}"
MODE="${1:-probe}"

if [ "$MODE" = "probe" ]; then
  curl -fsSL \
    -H "Authorization: Bearer ${BEATAPI_API_KEY:-}" \
    "${BASE_URL}/v1/models"
  exit 0
fi

: "${BEATAPI_API_KEY:?Set BEATAPI_API_KEY before calling /v1/messages}"

if [ "$MODE" = "messages" ]; then
  curl -fsSL -X POST "${BASE_URL}/v1/messages" \
    -H "Content-Type: application/json" \
    -H "anthropic-version: 2023-06-01" \
    -H "x-api-key: ${BEATAPI_API_KEY}" \
    -H "Authorization: Bearer ${BEATAPI_API_KEY}" \
    -d "{
      \"model\": \"${MODEL}\",
      \"max_tokens\": 512,
      \"messages\": [{\"role\": \"user\", \"content\": \"Write a minimal SVG loop with a deterministic window.seek(t) timeline.\"}]
    }"
  exit 0
fi

if [ "$MODE" = "cache" ]; then
  curl -fsSL -X POST "${BASE_URL}/v1/messages" \
    -H "Content-Type: application/json" \
    -H "anthropic-version: 2023-06-01" \
    -H "x-api-key: ${BEATAPI_API_KEY}" \
    -H "Authorization: Bearer ${BEATAPI_API_KEY}" \
    -d "{
      \"model\": \"${MODEL}\",
      \"max_tokens\": 512,
      \"system\": [{
        \"type\": \"text\",
        \"text\": \"Repository coding brief and visual animation constraints for multi-pass edits...\",
        \"cache_control\": {\"type\": \"ephemeral\"}
      }],
      \"messages\": [{\"role\": \"user\", \"content\": \"Adjust the camera easing curve without changing scene geometry.\"}]
    }"
  exit 0
fi

echo "Usage: bash curl/examples.sh [probe|messages|cache]" >&2
exit 1
