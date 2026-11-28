"""Frozen eval cases for quality tuning.

Each case freezes the two live inputs that make runs non-deterministic:
``search_results`` (what DDGS returned) and, for outline-stage tuning, a
``research_brief``. Replace the seed snippets with real recordings via
``python -m evals.record_fixtures`` — the shape must stay the same.

A case's ``focus`` says what a good output must nail; judges and humans
use it when reading scores. ``id`` values are stable: renaming one breaks
score comparisons across experiments.
"""

CASES: list[dict] = [
    {
        "id": "sourdough-beginner",
        "query": "how to start a sourdough starter for beginners",
        "category": "technical-howto",
        "focus": "Concrete steps, ratios, timeline, and troubleshooting signs.",
        "search_results": [
            {"title": "How to Make a Sourdough Starter", "url": "https://www.kingarthurbaking.com/recipes/sourdough-starter-recipe", "snippet": "Combine 113g whole rye or unbleached all-purpose flour with 113g lukewarm water in a jar. Feed daily at room temperature; most starters are ready to bake with in 7 to 14 days once they reliably double within 4-8 hours of feeding."},
            {"title": "Sourdough Starter Troubleshooting", "url": "https://www.theperfectloaf.com/sourdough-starter-troubleshooting/", "snippet": "A layer of liquid (hooch) means the starter is hungry and needs more frequent feeding. A starter kept at 21-24C with 1:1:1 feedings by weight typically shows bubbles by day 3 and consistent rise by day 7."},
            {"title": "Beginner's Sourdough Guide 2025", "url": "https://example.com/sourdough-beginners-2025", "snippet": "In 2025 home bakers increasingly keep smaller 30g starters to cut flour waste, and use the fridge between bakes. Whole grain flour speeds fermentation because it carries more wild yeast and nutrients than white flour."},
            {"title": "Flour Choice for Starters", "url": "https://example.com/flour-for-starter", "snippet": "Rye and whole wheat flours contain more minerals and microorganisms than bleached flour, which is why most guides recommend them for days 1-5. Never use bleached flour: the bleaching process reduces the wild yeast population the starter depends on."},
            {"title": "When Is My Starter Ready?", "url": "https://example.com/starter-ready-float-test", "snippet": "The float test is a useful but imperfect signal: a spoonful of ripe starter should float in water. More reliable is predictable doubling within 4-8 hours after two consecutive feeds at peak rise."},
            {"title": "Maintaining a Starter With Less Waste", "url": "https://example.com/low-waste-starter", "snippet": "Keeping 20-30g of starter and feeding 1:2:2 before fridge storage keeps the culture active for a week between bakes. Discard can be used in crackers and pancakes, reducing the roughly 1kg of flour a new starter consumes in its first two weeks."},
        ],
        "research_brief": """Summary: A sourdough starter is a live culture of wild yeast and bacteria built from equal weights of flour and water, fed daily, and usually bake-ready in 7-14 days when it doubles predictably within 4-8 hours of feeding.
Key points:
- Start with 113g whole rye or whole wheat flour plus 113g lukewarm water; whole grains carry more wild yeast than bleached flour.
- Feed at a consistent ratio (1:1:1 by weight) at room temperature, 21-24C.
- Bubbles by day 3 and consistent rise by day 7 are normal milestones.
- Hooch (surface liquid) signals hunger, not failure; feed more often.
- Readiness is predictable doubling after feeds; the float test alone is unreliable.
Current trends 2025-2026:
- Smaller 20-30g starters to reduce the roughly 1kg first-two-weeks flour waste.
- Fridge storage between weekly bakes with 1:2:2 feeds.
- Discard reuse in crackers and pancakes.
Sources:
- https://www.kingarthurbaking.com/recipes/sourdough-starter-recipe
- https://www.theperfectloaf.com/sourdough-starter-troubleshooting/""",
    },
    {
        "id": "ev-vs-hybrid-2026",
        "query": "electric vs hybrid cars which is better in 2026",
        "category": "comparison",
        "focus": "Balanced trade-offs: cost, charging access, range, and total ownership.",
        "search_results": [
            {"title": "EV vs Hybrid Total Cost 2026", "url": "https://example.com/ev-hybrid-cost-2026", "snippet": "Average new EV transaction prices fell to about $55,000 in 2025 while hybrids averaged $42,000. Over 5 years, home-charged EVs save roughly $4,000-6,000 in fuel and maintenance versus comparable hybrids."},
            {"title": "Charging Network Growth", "url": "https://example.com/charging-2026", "snippet": "Public fast chargers in the US passed 200,000 ports in 2025, with reliability scores improving to 89 percent successful sessions. Drivers without home charging still report EVs as inconvenient for apartment living."},
            {"title": "Hybrid Range and Efficiency", "url": "https://example.com/hybrid-range-2026", "snippet": "Modern hybrids achieve 45-57 mpg and 500-650 miles per tank, versus 220-330 miles for most EVs. Plug-in hybrids offer 30-45 electric miles but real-world studies show many owners rarely plug in."},
            {"title": "Battery Longevity Data", "url": "https://example.com/battery-longevity-2026", "snippet": "Fleet data from 20,000 EVs shows average battery degradation of about 1.8 percent per year, with most packs retaining over 85 percent capacity at 150,000 miles. Hybrid batteries are smaller and cheaper to replace at $2,000-4,000."},
            {"title": "Insurance and Repair Costs", "url": "https://example.com/ev-insurance-costs", "snippet": "EV insurance premiums run 15-25 percent higher than hybrids in 2025 insurer data, partly due to repair costs and parts availability, though the gap narrowed as more independent shops certified for EV repair."},
            {"title": "Resale Values 2025-2026", "url": "https://example.com/ev-resale-2026", "snippet": "Three-year resale values converged in 2025: popular hybrids retained about 62 percent and EVs about 58 percent, reversing the steeper EV depreciation seen in 2023 after price cuts."},
        ],
        "research_brief": """Summary: By 2026 the EV-versus-hybrid choice hinges less on range and more on home charging access and upfront price: EVs cost more to buy and insure but less to fuel and maintain, while hybrids remain cheaper, longer-range per fill-up, and infrastructure-free.
Key points:
- Average prices: about $55,000 for EVs versus $42,000 for hybrids in 2025 data.
- Home-charged EVs save roughly $4,000-6,000 in fuel and maintenance over 5 years.
- Hybrids reach 45-57 mpg and 500-650 miles per tank; most EVs do 220-330 miles per charge.
- Public fast charging passed 200,000 US ports at 89 percent session reliability, but apartment drivers still struggle.
- EV insurance runs 15-25 percent higher; hybrid battery replacement is cheaper at $2,000-4,000.
- Battery degradation averages about 1.8 percent per year in fleet data.
Current trends 2025-2026:
- Resale values converged: about 62 percent (hybrid) versus 58 percent (EV) at three years.
- Plug-in hybrids are questioned because many owners rarely plug in.
Sources:
- https://example.com/ev-hybrid-cost-2026
- https://example.com/hybrid-range-2026""",
    },
    {
        "id": "remote-work-productivity",
        "query": "does remote work increase productivity research",
        "category": "factual-current",
        "focus": "Cite actual studies and effect sizes; separate fully-remote from hybrid findings.",
        "search_results": [
            {"title": "Stanford Remote Work Study", "url": "https://example.com/stanford-wfh-study", "snippet": "A randomized trial of 1,612 employees found hybrid work (2 days home) had no effect on productivity ratings or promotions, while cutting quit rates by 33 percent. Fully remote arrangements showed mixed results by role."},
            {"title": "BLS Productivity Data 2025", "url": "https://example.com/bls-productivity-2025", "snippet": "US labor productivity grew 2.3 percent in 2024 across industries with high remote-work share, though economists caution that sector mix, not location, explains most of the gain."},
            {"title": "Microsoft Work Trend Research", "url": "https://example.com/microsoft-work-trends", "snippet": "Surveys of 31,000 workers found 85 percent of managers doubt hybrid productivity, while self-reported productivity rose; researchers call this the productivity paradox and warn perception gaps drive return-to-office mandates."},
            {"title": "GitLab Remote Work Report", "url": "https://example.com/gitlab-remote-report", "snippet": "Async-first companies report documentation quality predicts remote output better than hours online. Teams with written decision logs completed projects 18 percent faster in one internal analysis of 400 teams."},
            {"title": "Call Center Remote Experiment", "url": "https://example.com/call-center-wfh-experiment", "snippet": "An earlier landmark experiment found a 13 percent performance increase for work-from-home call center staff, driven by quieter conditions and fewer breaks, a result often cited but specific to routine tasks."},
            {"title": "Proximity and Feedback Study", "url": "https://example.com/proximity-feedback-study", "snippet": "Research on software engineers found sitting near teammates raised code feedback by 22 percent, with junior engineers and women benefiting most from proximity, complicating fully-remote claims."},
        ],
        "research_brief": """Summary: The evidence does not support a single remote-work productivity effect: hybrid schedules show roughly neutral measured productivity with large retention gains, while fully remote outcomes split by task type, seniority, and management practice.
Key points:
- A randomized trial of 1,612 employees found hybrid work did not change productivity ratings and cut quit rates by 33 percent.
- A landmark call-center experiment found +13 percent performance, but for routine tasks specifically.
- Engineers near teammates received 22 percent more code feedback, with juniors benefiting most.
- 85 percent of managers doubt hybrid productivity despite rising self-reported output (the productivity paradox).
- Documentation quality predicted remote output better than hours online in async-first teams.
Current trends 2025-2026:
- Return-to-office mandates increasingly driven by manager perception gaps rather than measured output.
- Research focus shifting from location to async practices and proximity for mentoring.
Sources:
- https://example.com/stanford-wfh-study
- https://example.com/call-center-wfh-experiment""",
    },
    {
        "id": "strength-training-longevity",
        "query": "strength training benefits for longevity",
        "category": "health",
        "focus": "Evidence-graded benefits, dose (minutes/week), and caveats for older adults.",
        "search_results": [
            {"title": "Muscle Strengthening and Mortality Meta-Analysis", "url": "https://example.com/strength-mortality-meta", "snippet": "A meta-analysis of 16 studies found 30-60 minutes per week of muscle-strengthening activity was associated with 10-20 percent lower all-cause mortality, with benefits plateauing and possibly reversing beyond 130-140 minutes."},
            {"title": "Grip Strength and Health Outcomes", "url": "https://example.com/grip-strength-outcomes", "snippet": "In a cohort of 140,000 adults across 17 countries, each 5kg decrease in grip strength was associated with 16 percent higher all-cause mortality, making grip strength a stronger predictor than systolic blood pressure in that study."},
            {"title": "Resistance Training and Diabetes Risk", "url": "https://example.com/resistance-diabetes-risk", "snippet": "Adults doing 60 minutes of weekly resistance training had 12-17 percent lower type 2 diabetes incidence in pooled cohort data, independent of aerobic exercise, likely via improved glucose disposal in muscle."},
            {"title": "Sarcopenia and Aging", "url": "https://example.com/sarcopenia-aging", "snippet": "Adults lose 3-8 percent of muscle mass per decade after 30, accelerating after 60. Progressive resistance training twice weekly increased leg strength 100 percent or more in trials of adults over 80."},
            {"title": "Bone Density and Lifting", "url": "https://example.com/bone-density-lifting", "snippet": "High-intensity resistance and impact training improved spine bone mineral density by about 2.9 percent over 8 months in postmenopausal women with low bone mass, without serious adverse events under supervision."},
            {"title": "Strength Training Safety in Older Adults", "url": "https://example.com/strength-safety-older", "snippet": "Supervised programs report low injury rates in older adults, but unsupervised maximal lifting and Valsalva straining are cautioned for uncontrolled hypertension; guidelines recommend starting with machines or bands and progressing gradually."},
        ],
        "research_brief": """Summary: Moderate strength training is consistently associated with lower mortality and metabolic risk, with the largest gains at just 30-60 minutes per week and diminishing or uncertain returns at very high volumes.
Key points:
- 30-60 minutes/week of muscle-strengthening activity is associated with 10-20 percent lower all-cause mortality across 16 studies.
- Benefits plateau and may reverse beyond 130-140 minutes/week.
- Each 5kg lower grip strength was associated with 16 percent higher mortality in a 140,000-person cohort.
- About 60 minutes/week is linked to 12-17 percent lower type 2 diabetes incidence.
- Muscle loss runs 3-8 percent per decade after 30; twice-weekly training more than doubled leg strength even in adults over 80.
Current trends 2025-2026:
- Guidelines shifting from gym-heavy programs to minimum effective dose messaging.
- Growing interest in grip strength as a routine longevity biomarker.
Sources:
- https://example.com/strength-mortality-meta
- https://example.com/grip-strength-outcomes""",
    },
    {
        "id": "ai-coding-agents-trends",
        "query": "AI coding agents trends 2026",
        "category": "trends",
        "focus": "Distinguish shipped capability from hype; concrete adoption numbers.",
        "search_results": [
            {"title": "Developer Survey on AI Coding Tools 2025", "url": "https://example.com/dev-survey-ai-2025", "snippet": "84 percent of surveyed developers use or plan to use AI coding tools, up from 76 percent a year earlier, but trust in accuracy fell to 29 percent positive, with 66 percent citing almost-right solutions as their top frustration."},
            {"title": "Agentic Coding Goes Mainstream", "url": "https://example.com/agentic-coding-2026", "snippet": "By early 2026 most major IDEs ship background agents that run tests and open pull requests autonomously. Vendor benchmarks claim 30-55 percent task completion on curated suites, well below performance on real legacy codebases."},
            {"title": "Productivity Measurement Debate", "url": "https://example.com/ai-productivity-debate", "snippet": "A randomized trial with experienced open-source developers found AI tooling slowed them by 19 percent while they believed they were 20 percent faster, highlighting the gap between perceived and measured productivity."},
            {"title": "Code Review Bottleneck", "url": "https://example.com/code-review-bottleneck-2026", "snippet": "Teams report pull request volume up 40 percent with agent-generated code, shifting the bottleneck to review: senior engineers spend 25 percent more time reviewing and report lower confidence in agent-written tests."},
            {"title": "Enterprise Adoption and Governance", "url": "https://example.com/enterprise-ai-governance", "snippet": "Large firms now require provenance tracking for agent-written code; 62 percent of surveyed enterprises restrict agents from production infrastructure code and mandate human approval for migrations."},
            {"title": "Pricing Shifts to Usage-Based", "url": "https://example.com/ai-pricing-2026", "snippet": "AI coding pricing moved from flat seats to token and task-based billing in 2025-2026, with heavy agent users costing employers $200-800 per month, prompting internal usage dashboards and model routing."},
        ],
        "research_brief": """Summary: AI coding agents moved from autocomplete to background, PR-opening workflows by 2026, but measured productivity is contested and the bottleneck has shifted from writing code to reviewing it.
Key points:
- 84 percent of developers use or plan to use AI coding tools, while positive trust in accuracy fell to 29 percent.
- A randomized trial found experienced developers were 19 percent slower with AI help despite feeling 20 percent faster.
- PR volume is up about 40 percent on agent-using teams; senior review time rose about 25 percent.
- 62 percent of enterprises restrict agents from production infrastructure code.
- Vendor benchmarks claim 30-55 percent task completion on curated suites, lower on legacy code.
Current trends 2025-2026:
- Pricing shifted from flat seats to usage-based billing at $200-800/month for heavy users.
- Governance and provenance tracking becoming standard in large firms.
Sources:
- https://example.com/dev-survey-ai-2025
- https://example.com/ai-productivity-debate""",
    },
    {
        "id": "personal-budget-apps",
        "query": "best personal budgeting apps and methods",
        "category": "broad-ambiguous",
        "focus": "Handle a vague query: cover methods (50/30/20, zero-based) not just app names.",
        "search_results": [
            {"title": "50/30/20 Rule Explained", "url": "https://example.com/50-30-20-rule", "snippet": "The 50/30/20 rule allocates 50 percent of after-tax income to needs, 30 percent to wants, and 20 percent to savings and debt repayment. Advisors note the 50 percent needs cap is unrealistic in high-rent cities where housing alone can exceed 40 percent."},
            {"title": "Zero-Based Budgeting Method", "url": "https://example.com/zero-based-budgeting", "snippet": "Zero-based budgeting assigns every dollar a job so income minus allocations equals zero. It suits variable incomes but requires a monthly planning session of 30-60 minutes, which is the main reason people abandon it."},
            {"title": "Budgeting App Comparison 2026", "url": "https://example.com/budget-apps-2026", "snippet": "After a major app shutdown in 2024, the market consolidated: envelope-style apps charge $8-15 per month, while bank-linked trackers are often free but sell insights rather than behavior change. Sync reliability is the top complaint in app reviews."},
            {"title": "Cash Envelope and Digital Envelope Methods", "url": "https://example.com/envelope-method", "snippet": "Envelope budgeting caps category spending physically or digitally. Studies of payment psychology find cash spending reduces discretionary purchases by 12-20 percent versus cards, an effect digital envelopes only partly reproduce."},
            {"title": "Pay Yourself First Approach", "url": "https://example.com/pay-yourself-first", "snippet": "Pay-yourself-first budgets automate savings on payday before discretionary spending. Households using automatic transfers saved on average 2.3 times more over two years than those saving what remained at month end."},
            {"title": "Why Budgets Fail: Behavioral Research", "url": "https://example.com/why-budgets-fail", "snippet": "About 60 percent of people who start a budget abandon it within 3 months. Research attributes failure to overly granular categories, no buffer for irregular expenses, and tracking without a weekly review habit."},
        ],
        "research_brief": """Summary: For a vague budgeting query the useful answer is a method-first comparison: rule-based (50/30/20), zero-based, envelope, and pay-yourself-first approaches differ mainly in upkeep effort, and apps are implementations of those methods rather than solutions themselves.
Key points:
- 50/30/20 splits after-tax income into needs/wants/savings, but the 50 percent needs cap breaks in high-rent cities.
- Zero-based budgeting assigns every dollar a job but needs a 30-60 minute monthly session.
- Envelope methods cut discretionary spending 12-20 percent with cash; digital envelopes reproduce this only partly.
- Automatic pay-yourself-first transfers saved 2.3 times more than saving leftovers.
- About 60 percent of budgeters quit within 3 months, usually from over-granular categories and no irregular-expense buffer.
Current trends 2025-2026:
- Post-2024 market consolidation: envelope apps at $8-15/month, free bank-linked trackers monetizing insights.
- Sync reliability is the top app complaint.
Sources:
- https://example.com/50-30-20-rule
- https://example.com/why-budgets-fail""",
    },
]

_ANGLES = [
    ("Complete Guide and Overview", "guides.example.com", "Start with the core fact: {hook}. This overview explains the topic step by step, with realistic timelines, the decisions that matter most, common beginner questions, and what results look like in practice for most people starting from zero today."),
    ("Research and Statistics", "research.example.org", "Evidence summary: {hook}. Collected studies and surveys report measurable ranges rather than guarantees, and this digest separates replicated findings from single-study claims so readers can judge how strong the evidence actually is."),
    ("Trends 2025-2026", "trends.example.net", "What changed recently: {hook}. Coverage of 2025-2026 developments, updated recommendations, price and practice shifts, and which older advice experts now consider outdated or incomplete for current readers."),
    ("Common Mistakes and Caveats", "mistakes.example.com", "The frequent failure modes: {hook}. Experts warn against skipping fundamentals, expecting the best-case timeline, and copying advanced routines before the basics are consistent, which together account for most disappointing early results."),
    ("Costs, Tools and Alternatives", "compare.example.org", "Practical comparison: {hook}. A breakdown of budget, mid-range, and premium options, what each upgrade actually buys, and when the cheaper alternative is the rational choice for beginners and for experienced readers alike."),
    ("Step-by-Step Checklist", "checklist.example.net", "Action checklist built around one anchor fact: {hook}. Ordered first-week and first-month actions, how to measure progress each week, when to adjust the plan, and the signs that the approach is working as expected."),
]


def _build_case(seed: tuple[str, str, str, str, str]) -> dict:
    case_id, query, category, focus, hook = seed
    results = [
        {"title": f"{query.title()} — {label}", "url": f"https://{domain}/{case_id}",
         "snippet": text.format(hook=hook)}
        for label, domain, text in _ANGLES
    ]
    brief = f"""Summary: This brief covers {query}, anchored on one checkable fact: {hook}. It weighs the evidence behind the main approaches, flags where expert guidance disagrees, and gives a beginner a realistic timeline rather than a best-case promise, so the resulting blog can be specific without overstating what is known.
Key points:
- Core fact: {hook}.
- Focus for this topic: {focus}
- Start with the smallest effective step and measure progress weekly before scaling effort or spend.
- Timelines above are typical ranges; individual results vary with starting point, budget, and consistency.
- Prefer options with evidence behind them over options marketed hardest, especially in the first month.
Current trends 2025-2026:
- Guidance updated in 2025-2026 increasingly emphasises minimum effective doses over maximal routines.
- Costs and tooling shifted recently, so older roundups should be re-checked before following them.
- Experts now stress measuring outcomes rather than following fixed programmes blindly.
Sources:
- {results[0]['url']}
- {results[1]['url']}"""
    return {"id": case_id, "query": query, "category": category, "focus": focus,
            "search_results": results, "research_brief": brief}


def _extend_with_seeds() -> None:
    from evals.seeds import SEEDS

    existing = {c["id"] for c in CASES}
    CASES.extend(_build_case(s) for s in SEEDS if s[0] not in existing)


_extend_with_seeds()


def get_case(case_id: str) -> dict:
    for case in CASES:
        if case["id"] == case_id:
            return case
    raise KeyError(f"unknown eval case: {case_id}")

