"""Quality-tuning runner: score pipeline nodes on frozen cases.

Run from ``backend/``:

    python -m evals.run_eval --stage summarize --label baseline
    python -m evals.run_eval --stage outline --judge --label prompt-v2
    python -m evals.run_eval --stage outline --compare evals/results/<old>.json

Tuning loop: edit a prompt/temperature in src/graph.py, re-run with a new
``--label``, and read the delta table. The local JSON in evals/results/
is the source of truth; LangSmith upload (``--langsmith``) is a mirror
and is skipped with a warning when LANGSMITH_API_KEY is unset.
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

RESULTS_DIR = Path(__file__).parent / "results"
LANGSMITH_DATASET = "blogger-quality-tuning-v1"


def _selected_cases(ids: str | None) -> list[dict]:
    from evals.dataset import CASES, get_case

    if not ids:
        return list(CASES)
    return [get_case(i.strip()) for i in ids.split(",") if i.strip()]


def _state_for(case: dict, stage: str) -> dict:
    base = {"query": case["query"], "search_results": [], "research_brief": "",
            "research_approved": False, "research_feedback": "", "research_revisions": 0,
            "outline": [], "sections": [], "outline_feedback": "",
            "outline_revisions": 0, "outline_approved": False}
    if stage == "summarize":
        base["search_results"] = case["search_results"]
    else:
        base["research_brief"] = case["research_brief"]
    return base


async def _run_case(case: dict, stage: str, use_judge: bool, judge_model: str | None) -> dict:
    from evals import evaluators, judge
    from src import graph
    from src.usage import UsageCollector

    state = _state_for(case, stage)
    collector = UsageCollector(query=case["query"])
    row: dict = {"case_id": case["id"], "category": case["category"], "stage": stage}
    with collector:
        if stage == "summarize":
            out = await graph.summarize_node(state)
            brief = out.get("research_brief", "")
            row["output"] = brief
            row["scores"] = {**evaluators.score_research(case["search_results"]),
                             **evaluators.score_brief(brief, case["search_results"])}
            if use_judge:
                row["scores"].update(await judge.judge_brief(
                    case["query"], case["search_results"], brief, case.get("focus", ""), judge_model))
        else:
            out = await graph.outline_node(state)
            sections = out.get("sections", [])
            row["output"] = sections
            row["scores"] = evaluators.score_outline(sections, case["research_brief"])
            row["outline_approved_next"] = None
            if use_judge:
                row["scores"].update(await judge.judge_outline(
                    case["query"], case["research_brief"], sections, case.get("focus", ""), judge_model))
    row["mean"] = evaluators.mean_score({k: v for k, v in row["scores"].items() if isinstance(v, (int, float))})
    row["usage"] = collector.summary()
    return row


def _means(rows: list[dict]) -> dict[str, float]:
    keys: set[str] = set()
    for r in rows:
        keys.update(k for k, v in r["scores"].items() if isinstance(v, (int, float)))
    out = {}
    for k in sorted(keys):
        vals = [r["scores"][k] for r in rows if isinstance(r["scores"].get(k), (int, float))]
        out[k] = round(sum(vals) / len(vals), 3) if vals else 0.0
    out["mean"] = round(sum(r["mean"] for r in rows) / len(rows), 3) if rows else 0.0
    out["total_tokens"] = sum(r["usage"]["total_tokens"] for r in rows)
    out["est_cost_usd"] = round(sum(r["usage"]["est_cost_usd"] for r in rows), 6)
    return out


def _print_report(report: dict, compare: dict | None) -> None:
    print(f"\n== {report['label']} | stage={report['stage']} | cases={len(report['rows'])} "
          f"| judge={report['judge']} | rubric={report['rubric_version']} ==")
    for r in sorted(report["rows"], key=lambda x: x["mean"]):
        print(f"  {r['mean']:.3f}  {r['case_id']:<28} tokens={r['usage']['total_tokens']}")
        weak = sorted((k for k, v in r["scores"].items() if isinstance(v, (int, float))), key=lambda k: r["scores"][k])[:3]
        weakest = ", ".join(f"{k}={r['scores'][k]}" for k in weak)
        print(f"         weakest: {weakest}")
        if r["scores"].get("judge_rationale"):
            print(f"         judge: {r['scores']['judge_rationale']}")
    print(f"  MEANS: {json.dumps(report['means'])}")
    if compare:
        old = compare.get("means", {})
        deltas = {k: round(v - old[k], 3) for k, v in report["means"].items()
                  if isinstance(v, (int, float)) and isinstance(old.get(k), (int, float))}
        print(f"  DELTA vs {compare.get('label', 'previous')}: {json.dumps(deltas)}")


def upload_langsmith(report: dict, cases: list[dict]) -> str:
    """Mirror dataset + scores to LangSmith. Returns a status string."""
    if not os.getenv("LANGSMITH_API_KEY"):
        return "skipped: LANGSMITH_API_KEY not set"
    try:
        from langsmith import Client

        client = Client()
        dataset = next((d for d in client.list_datasets(dataset_name=LANGSMITH_DATASET)), None)
        if dataset is None:
            dataset = client.create_dataset(LANGSMITH_DATASET, description="Blogger quality-tuning frozen cases")
            client.create_examples(
                dataset_id=dataset.id,
                examples=[{"inputs": {"query": c["query"], "stage": report["stage"]},
                           "outputs": {"focus": c.get("focus", "")},
                           "metadata": {"case_id": c["id"], "category": c["category"]}} for c in cases],
            )
        for r in report["rows"]:
            run = client.create_run(
                name=f"{report['label']}:{r['case_id']}", run_type="chain",
                inputs={"query": r["case_id"], "stage": r["stage"]},
                outputs={"mean": r["mean"]}, extra={"metadata": {"label": report["label"]}},
                dataset_id=dataset.id,
            )
            for key, value in r["scores"].items():
                if isinstance(value, (int, float)):
                    client.create_feedback(run.id, key=key, score=float(value))
        return f"uploaded dataset={LANGSMITH_DATASET} runs={len(report['rows'])}"
    except Exception as exc:  # upload must never fail a tuning run
        return f"failed: {type(exc).__name__}: {exc}"


async def _amain(args) -> int:
    from evals.judge import RUBRIC_VERSION
    from src import graph

    cases = _selected_cases(args.cases)
    stages = ["summarize", "outline"] if args.stage == "all" else [args.stage]
    rows: list[dict] = []
    for stage in stages:
        for case in cases:
            print(f"running {stage}: {case['id']} ...", flush=True)
            try:
                rows.append(await _run_case(case, stage, args.judge, args.judge_model))
            except Exception as exc:
                print(f"  ERROR {case['id']}: {type(exc).__name__}: {exc}", file=sys.stderr)
                return 1
    report = {"label": args.label, "stage": args.stage, "judge": bool(args.judge),
              "judge_model": args.judge_model or os.getenv("EVAL_JUDGE_MODEL", "gpt-4o"),
              "pipeline_model": graph.MODEL, "rubric_version": RUBRIC_VERSION,
              "created_at": datetime.now(timezone.utc).isoformat(), "rows": rows}
    report["means"] = _means(rows)
    compare = None
    if args.compare:
        compare = json.loads(Path(args.compare).read_text())
    _print_report(report, compare)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    out = Path(args.out) if args.out else RESULTS_DIR / f"{stamp}-{args.stage}-{args.label}.json"
    out.write_text(json.dumps(report, indent=2))
    print(f"  saved: {out}")
    if args.langsmith:
        print(f"  langsmith: {upload_langsmith(report, cases)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Quality-tuning evals on frozen cases")
    parser.add_argument("--stage", choices=["summarize", "outline", "all"], default="outline")
    parser.add_argument("--label", default="baseline", help="experiment name, e.g. baseline or prompt-v2")
    parser.add_argument("--cases", default=None, help="comma-separated case ids (default: all)")
    parser.add_argument("--judge", action="store_true", help="also run the LLM judge (needs OPENAI_API_KEY)")
    parser.add_argument("--judge-model", default=None, help="default: $EVAL_JUDGE_MODEL or gpt-4o")
    parser.add_argument("--compare", default=None, help="previous report JSON to diff means against")
    parser.add_argument("--out", default=None, help="output JSON path (default: evals/results/<time>-<stage>-<label>.json)")
    parser.add_argument("--langsmith", action="store_true", help="mirror dataset + scores to LangSmith")
    return asyncio.run(_amain(parser.parse_args(argv)))


if __name__ == "__main__":
    raise SystemExit(main())
