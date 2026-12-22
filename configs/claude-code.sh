#!/usr/bin/env bash
# Run Claude Code against BeatAPI LIVE claude-opus-5-6 ($1.40/$7.00, 65% off official list).
# Set CLAUDE_MODEL=claude-sonnet-5-6 ($0.70/$3.50) for cost-optimized runs; fallback URL: https://api.beatapi.io
export ANTHROPIC_BASE_URL="https://direct.beatapi.io"
export ANTHROPIC_API_KEY="sk-your-beatapi-key"
export CLAUDE_MODEL="claude-opus-5-6"
claude --model "$CLAUDE_MODEL"
