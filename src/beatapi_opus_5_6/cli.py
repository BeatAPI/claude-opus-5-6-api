"""CLI entry point for beatapi-claude-opus-5-6."""
from __future__ import annotations

import argparse
import json
import sys

from .client import estimate_cost, probe_models, send_message


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="beatapi-opus-5-6",
        description="Claude Opus 5.6 API Day-1 probe & live claude-opus-5-5 Messages API helper via BeatAPI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("probe", help="Zero-cost GET /v1/models check for Claude Opus 5.6 availability.")

    cost_p = sub.add_parser("cost", help="Estimate Prompt Caching cost on BeatAPI vs official rates.")
    cost_p.add_argument("--input", type=int, default=120_000)
    cost_p.add_argument("--cached", type=int, default=800_000)
    cost_p.add_argument("--output", type=int, default=48_000)

    msg_p = sub.add_parser("message", help="Send a paid /v1/messages request using BEATAPI_API_KEY.")
    msg_p.add_argument("prompt", help="User prompt text.")
    msg_p.add_argument("--system", default="", help="Optional cacheable system context.")
    msg_p.add_argument("--no-cache", action="store_true", help="Disable ephemeral prompt caching.")
    msg_p.add_argument("--max-tokens", type=int, default=1024)

    args = parser.parse_args(argv)
    if args.command == "probe":
        print(json.dumps(probe_models(), indent=2))
        return 0
    if args.command == "cost":
        print(json.dumps(estimate_cost(args.input, args.cached, args.output), indent=2))
        return 0
    if args.command == "message":
        res = send_message(
            prompt=args.prompt,
            system_context=args.system,
            enable_cache=not args.no_cache,
            max_tokens=args.max_tokens,
        )
        print(json.dumps(res, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
