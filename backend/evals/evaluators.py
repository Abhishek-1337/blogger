"""Deterministic scorers for quality tuning. All return floats in [0, 1].

These are cheap proxies, not truth: they catch structural and grounding
regressions while you iterate prompts, so the LLM judge (judge.py) is
only spent on the runs that pass here. Keep them pure — no I/O, no LLM.
"""

import re
from urllib.parse import urlparse

_WORD = re.compile(r"[a-z0-9]+")
_URL = re.compile(r"https?://[^\s)\]]+")
_GENERIC_TITLES = {"introduction", "overview", "conclusion", "summary", "background", "getting started", "final thoughts", "wrap up"}
_STOPWORDS = {"the", "a", "an", "and", "or", "of", "to", "in", "for", "on", "with", "is", "are", "how", "what", "why"}


def _words(text: str) -> list[str]:
    return _WORD.findall((text or "").lower())


def _key_terms(text: str, limit: int = 40) -> set[str]:
    seen: list[str] = []
    for w in _words(text):
        if len(w) > 3 and w not in _STOPWORDS and w not in seen:
            seen.append(w)
        if len(seen) >= limit:
            break
    return set(seen)


def score_research(search_results: list[dict]) -> dict[str, float]:
    """Frozen-fixture sanity: is this evidence usable at all?"""
    results = [r for r in (search_results or []) if isinstance(r, dict)]
    urls = [r.get("url", "") for r in results if r.get("url")]
    domains = {urlparse(u).netloc for u in urls if urlparse(u).netloc}
    snippets = [(r.get("snippet") or "") for r in results]
    count = min(len(results) / 6.0, 1.0)
    dedupe = (len(set(urls)) / len(urls)) if urls else 0.0
    diversity = min(len(domains) / 4.0, 1.0) if domains else 0.0
    substance = (
        sum(1 for s in snippets if len(s) >= 80) / len(snippets) if snippets else 0.0
    )
    return {"count": round(count, 3), "dedupe": round(dedupe, 3),
            "domain_diversity": round(diversity, 3), "snippet_substance": round(substance, 3)}


def _brief_section(brief: str, header: str) -> str:
    match = re.search(
        rf"(?m)^{header}\s*:?(.*?)(?=^(?:Key points|Current trends|Sources)\s*:?|\Z)",
        brief or "", re.IGNORECASE | re.DOTALL)
    return match.group(1).strip() if match else ""


def score_brief(brief: str, search_results: list[dict]) -> dict[str, float]:
    """Structure + grounding of a summarize_node output against its evidence."""
    brief = brief or ""
    has_summary = bool(_brief_section(brief, "Summary"))
    key_points = _brief_section(brief, "Key points")
    trends = _brief_section(brief, "Current trends")
    sources = _brief_section(brief, "Sources")
    structure = sum([has_summary, bool(key_points), bool(trends), bool(sources)]) / 4.0
    n_key = len([ln for ln in key_points.splitlines() if ln.strip().startswith(("-", "*"))])
    key_count = 1.0 if 5 <= n_key <= 7 else (0.5 if 3 <= n_key <= 9 else 0.0)
    n_trends = len([ln for ln in trends.splitlines() if ln.strip().startswith(("-", "*"))])
    trend_count = 1.0 if 3 <= n_trends <= 5 else (0.5 if n_trends else 0.0)
    evidence_urls = {r.get("url", "") for r in (search_results or []) if r.get("url")}
    cited = set(_URL.findall(sources))
    grounding = (len(cited & evidence_urls) / len(cited)) if cited else 0.0
    summary_words = len(_words(_brief_section(brief, "Summary")))
    summary_len = 1.0 if 40 <= summary_words <= 120 else (0.5 if summary_words >= 15 else 0.0)
    return {"structure": round(structure, 3), "key_point_count": round(key_count, 3),
            "trend_count": round(trend_count, 3), "source_grounding": round(grounding, 3),
            "summary_length": round(summary_len, 3)}


def score_outline(sections: list[dict], research_brief: str) -> dict[str, float]:
    """Structure + specificity + brief coverage of an outline_node output."""
    sections = [s for s in (sections or []) if isinstance(s, dict)]
    n = len(sections)
    section_count = 1.0 if 4 <= n <= 6 else (0.5 if n in (3, 7) else 0.0)
    bullet_scores = []
    specificity = []
    concrete = []
    for s in sections:
        bullets = [b for b in (s.get("bullets") or []) if str(b).strip()]
        bullet_scores.append(1.0 if 3 <= len(bullets) <= 5 else (0.5 if bullets else 0.0))
        title = (s.get("title") or "").strip().lower()
        specificity.append(0.0 if (not title or title in _GENERIC_TITLES or len(title) < 8) else 1.0)
        concrete.append(
            sum(1 for b in bullets if len(_words(str(b))) >= 5) / len(bullets) if bullets else 0.0
        )
    avg = lambda xs: sum(xs) / len(xs) if xs else 0.0  # noqa: E731
    brief_terms = _key_terms(research_brief)
    outline_text = " ".join(
        f"{s.get('title', '')} {' '.join(str(b) for b in (s.get('bullets') or []))}" for s in sections
    )
    covered = brief_terms & set(_words(outline_text))
    coverage = (len(covered) / len(brief_terms)) if brief_terms else 0.0
    titles = [(s.get("title") or "").strip().lower() for s in sections]
    title_dedupe = (len(set(titles)) / len(titles)) if titles else 0.0
    return {"section_count": round(section_count, 3), "bullet_count": round(avg(bullet_scores), 3),
            "title_specificity": round(avg(specificity), 3), "bullet_concreteness": round(avg(concrete), 3),
            "brief_coverage_proxy": round(coverage, 3), "title_dedupe": round(title_dedupe, 3)}


def mean_score(scores: dict[str, float]) -> float:
    return round(sum(scores.values()) / len(scores), 3) if scores else 0.0
