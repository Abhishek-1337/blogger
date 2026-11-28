# Quality-tuning evals

Score the `summarize` and `outline` nodes on frozen cases so you can
change a prompt or temperature and see whether quality moved, instead
of eyeballing one blog post. The regression-gate use of the same
scores comes later; tuning comes first.

## The tuning loop

Run everything from `backend/`:

```bash
source .venv/bin/activate
python -m evals.run_eval --stage outline --label baseline
# edit a prompt/temperature in src/graph.py
python -m evals.run_eval --stage outline --label prompt-v2 --compare evals/results/<baseline>.json
```

Add `--judge` for LLM-as-judge scores (uses `$EVAL_JUDGE_MODEL`, default
`gpt-4o`, judging the `gpt-4o-mini` pipeline). Add `--langsmith` to
mirror the dataset and scores to LangSmith (`LANGSMITH_API_KEY`);
without the key it skips with a warning and the local JSON in
`evals/results/` remains the source of truth.

Reports rank cases by mean score and name each case's weakest metrics
plus the judge's rationale — tune against the weakest case first.
Deterministic scores in `evaluators.py` are structural proxies
(structure, grounding of cited sources, brief-coverage overlap); the
judge in `judge.py` scores groundedness, coverage, and specificity
1-5. Bump `RUBRIC_VERSION` there when a rubric prompt changes.

## Cases and fixtures

`dataset.py` holds 106 frozen cases (6 hand-written plus 100 built
from `seeds.py`) across how-to, comparison, factual, health, trends,
broad-ambiguous, and finance-career queries. For a fast tuning loop
use `--cases <id>,<id>` or one category-sized subset; run all 106
only for a milestone comparison, since each case costs a real LLM call. Each freezes
`search_results` for the summarize stage and a `research_brief` for
the outline stage, plus a `focus` line stating what good looks like.
Seed snippets use `example.com` URLs and should be replaced per case
with one live recording:

```bash
python -m evals.record_fixtures sourdough-beginner
```

Paste the output into that case, then never record again unless you
deliberately want a new fixture. Case `id`s are stable — renaming one
breaks comparisons across experiments.

## Knobs worth tuning first

- `outline_node` temperature (0.7) and its 4-6 section / 3-5 bullet rules.
- `summarize_node` prompt (0.3): brief structure and source discipline.
- `verify_outline_node` strictness (0.2): watch whether approvals track
  judge coverage, using `--stage outline` plus the outline scores.

New metrics go in `evaluators.py` (pure, unit-tested in
`tests/test_evals.py`); new cases go in `dataset.py` with >=6 results.
