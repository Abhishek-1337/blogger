"""LLM-as-judge for quality tuning. Scores are 1-5, returned as 0-1.

The judge must not be the model under tune at the same temperature:
default ``EVAL_JUDGE_MODEL=gpt-4o`` (fallback ``gpt-4o-mini``) judging
``gpt-4o-mini`` pipeline output. Bump RUBRIC_VERSION whenever a rubric
prompt changes, or scores across experiments are not comparable.
"""

import os

from pydantic import BaseModel, Field

RUBRIC_VERSION = "v1"
DEFAULT_JUDGE_MODEL = "gpt-4o"


class BriefJudgment(BaseModel):
    groundedness: int = Field(ge=1, le=5, description="Claims supported by the evidence snippets; 5=no invented facts/numbers/sources")
    coverage: int = Field(ge=1, le=5, description="Brief covers the important evidence angles; 5=no major angle missing")
    specificity: int = Field(ge=1, le=5, description="Concrete facts, numbers, examples; 5=dense specifics, 1=generic filler")
    rationale: str = Field(description="One or two sentences naming the strongest gap")


class OutlineJudgment(BaseModel):
    coverage: int = Field(ge=1, le=5, description="Outline covers the brief's key points; 5=no major gap")
    flow: int = Field(ge=1, le=5, description="Sections in logical narrative order, each building on the previous")
    specificity: int = Field(ge=1, le=5, description="Titles specific and bullets concrete/grounded; 1=generic filler")
    rationale: str = Field(description="One or two sentences naming the strongest gap")


def _judge_llm(model: str | None = None):
    from langchain_openai import ChatOpenAI

    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY not set; cannot run the judge.")
    return ChatOpenAI(model=model or os.getenv("EVAL_JUDGE_MODEL", DEFAULT_JUDGE_MODEL), temperature=0)


def _norm(value: int) -> float:
    return round(value / 5.0, 3)


async def judge_brief(query: str, search_results: list[dict], brief: str, focus: str = "", model: str | None = None) -> dict:
    evidence = "\n".join(
        f"- {r.get('title', '')} ({r.get('url', '')}): {r.get('snippet', '')}" for r in search_results
    )
    prompt = f"""You are a strict blog-research evaluator (rubric {RUBRIC_VERSION}). Topic: "{query}"
Case focus: {focus or "(none)"}

Evidence the brief was allowed to use:
{evidence}

Research brief to score:
{brief}

Score 1-5 on groundedness, coverage, and specificity as defined.
Penalize any fact, number, or source not present in the evidence."""
    verdict = await _judge_llm(model).with_structured_output(BriefJudgment).ainvoke(prompt)
    return {"judge_groundedness": _norm(verdict.groundedness), "judge_coverage": _norm(verdict.coverage),
            "judge_specificity": _norm(verdict.specificity), "judge_rationale": verdict.rationale}


async def judge_outline(query: str, research_brief: str, sections: list[dict], focus: str = "", model: str | None = None) -> dict:
    outline_text = "\n".join(
        f"{i}. {s.get('title', '')}\n" + "\n".join(f"   - {b}" for b in s.get("bullets", []))
        for i, s in enumerate(sections, 1)
    )
    prompt = f"""You are a strict blog-outline evaluator (rubric {RUBRIC_VERSION}). Topic: "{query}"
Case focus: {focus or "(none)"}

Research brief the outline must cover:
{research_brief}

Proposed outline:
{outline_text}

Score 1-5 on coverage, flow, and specificity as defined.
Penalize generic titles, overlapping sections, and bullets not grounded in the brief."""
    verdict = await _judge_llm(model).with_structured_output(OutlineJudgment).ainvoke(prompt)
    return {"judge_coverage": _norm(verdict.coverage), "judge_flow": _norm(verdict.flow),
            "judge_specificity": _norm(verdict.specificity), "judge_rationale": verdict.rationale}
