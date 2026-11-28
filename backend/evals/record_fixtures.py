"""Record real DDGS results once, to replace a case's seed snippets.

Run from ``backend/`` (this is the only eval step that touches the live web):

    python -m evals.record_fixtures sourdough-beginner
    python -m evals.record_fixtures --query "a new topic" --angles 4

Paste the printed JSON into evals/dataset.py for that case. Recorded
fixtures are then frozen: tuning runs never call DDGS again.
"""

import argparse
import asyncio
import json

from evals.dataset import get_case
from src.tools import aweb_search

ANGLES = ["{q}", "{q} 2025 2026 trends", "{q} statistics research", "{q} common mistakes"]


async def record(query: str, angles: int) -> list[dict]:
    collected: list[dict] = []
    seen: set[str] = set()
    for template in ANGLES[:angles]:
        for r in await aweb_search(template.format(q=query), max_results=5):
            url = r.get("url", "")
            if url and url not in seen:
                seen.add(url)
                collected.append(r)
    return collected[:12]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Record frozen search fixtures from live DDGS")
    parser.add_argument("case_id", nargs="?", default=None, help="existing case id (uses its query)")
    parser.add_argument("--query", default=None, help="ad-hoc query for a new case")
    parser.add_argument("--angles", type=int, default=4)
    args = parser.parse_args(argv)
    query = args.query or (get_case(args.case_id)["query"] if args.case_id else None)
    if not query:
        parser.error("give a case_id or --query")
    results = asyncio.run(record(query, args.angles))
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
