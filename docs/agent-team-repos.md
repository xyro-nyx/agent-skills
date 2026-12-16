# Multi-Agent Team & Skill Repos — Curated Index

Phased, role-based multi-agent teams and reusable agent skills across software
engineering, app/web development, long-form fiction, and autonomous research.
Installed skills live in `../skills/`; the rest are frameworks to clone.

## Installed as skills (in this repo)

| Skill pack | Source | What you get |
|---|---|---|
| bmad* (31 skills) | bmad-code-org/BMAD-METHOD | Analyst, PM, Architect, Scrum Master, Dev, QA role agents + phased prd.md/architecture.md workflow |
| superpowers | obra/superpowers | Brainstorm → plan → subagent-driven dev → TDD verification |
| ralph-loop*, ralph-tui* | andrelandgraf/fullstackrecipes, subsy/ralph-tui | Autonomous task-loop workflows from prd.json |
| agency personas | msitarzewski/agency-agents | 50+ markdown role personas (see its repo — no SKILL.md, copy into your rules dir) |
| skill packs | VoltAgent/awesome-agent-skills | Community awesome-list of SKILL.md packs (reference list) |

## Frameworks (clone, not skills)

**Software engineering teams:** FoundationAgents/MetaGPT (PM→Architect→Engineer→QA), OpenBMB/ChatDev (CEO→CTO→Programmer→Tester), princeton-nlp/SWE-agent (issue→patch→regression), All-Hands-AI/OpenHands (plan→sandbox→PR).

**Orchestration:** langchain-ai/langgraph (stateful graphs, human gates), crewAIInc/crewAI (sequential/hierarchical crews), microsoft/agent-framework (Magentic-One task ledger).

**Novel pipelines:** nlr-ai/kinos (10-agent file-coordinated novels), rinadelph/NovelWeaver (bible→outline→draft loops), mshumer/gpt-author (plot→chapters→EPUB), crewAI-examples/write_a_book_with_flows.

**Research:** HKUDS/AutoResearchClaw (idea→paper pipeline), assafelovic/gpt-researcher (planner→parallel exec→publisher), stanford-oval/storm (persona interviews→cited article), langchain-ai/open_deep_research (supervisor→researchers→reflection).

## The 3-step pattern

1. Pick a foundation repo (BMAD for IDE work, MetaGPT for terminal-driven generation).
2. File-based handoffs: `/docs` or `/artifacts` (prd.md, architecture.md, lore_bible.md) as each phase's source of truth.
3. Layer domain skills: drop SKILL.md packs from `../skills/` into `.claude/skills` or your agent rules dir.
