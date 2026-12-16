#!/usr/bin/env bash
# Run Claude Code against BeatAPI today on claude-opus-5-5 (65% off official list).
# Day-1 Opus 5.6 swap: change CLAUDE_MODEL after Anthropic announces the official ID.
export ANTHROPIC_BASE_URL="https://api.beatapi.io"
export ANTHROPIC_API_KEY="sk-your-beatapi-key"
export CLAUDE_MODEL="claude-opus-5-5"
claude --model "$CLAUDE_MODEL"
