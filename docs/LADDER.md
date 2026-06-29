# The ladder: from primitive to program

## The argument in one breath

A `for` loop is not a program. It's a control-flow primitive — necessary,
legible, runnable tonight, and meaningless until something organizes it. The
agent loop is the same kind of object: a `while` wrapped around a sampler. The
field reached for the loop primitive *by name* (the Ralph loop literally is
`while :; do cat PROMPT.md | agent; done`), which tells you exactly which rung
of the ladder we're standing on.

In classical programming we climbed:

```
primitives  (if / for / while)
  → procedures        (abstraction, reuse)
    → types / contracts   (what goes in, what comes out)
      → modules           (composition)
        → architecture     (patterns, frameworks)
          → paradigms       (whole ways of building)
```

Agent engineering today: the primitive is solid, a few patterns are named
(orchestrator-worker, evaluator-optimizer, router), protocols are emerging
(MCP, A2A). The middle of the ladder — composable units with enforced
contracts, a type system between agents, a real module boundary — is missing.
**We named the loop before we named the program.**

## The one disanalogy that changes everything

A `for` loop is deterministic. The agent loop wraps a *stochastic* core. That
single fact inverts the hardest problem:

- In classical CS, **halting** is the pathological edge case you prove away.
- In agent loops, **halting is the central engineering problem** — the whole
  discipline is about a loop that knows when to stop and whether the result is
  acceptable.

So the missing "program" layer probably won't look like classical software
architecture. Its real ancestors are **control theory** (convergence, stability,
attractors), **distributed systems** (coordination, fault tolerance), and
**mechanism design** (incentives among agents). Which is multi-agent territory.

## Reading list

**Primary sources (the discourse)**
- Addy Osmani, *Loop Engineering* — https://addyosmani.com/blog/loop-engineering/
- Anthropic, *Building Effective Agents* — https://www.anthropic.com/research/building-effective-agents
- Anthropic, *Effective context engineering for AI agents*

**The technique (Ralph)**
- Huntley original — https://ghuntley.com/ralph/
- https://github.com/ghuntley/how-to-ralph-wiggum
- Official plugin — https://github.com/anthropics/claude-code (the `ralph-wiggum` plugin: a Stop hook re-feeds the prompt until completion)
- https://github.com/mikeyobrien/ralph-orchestrator (hat-based, MCP, backpressure gates)

**Research (the missing layer, named)**
- *Agentic Software Engineering* — https://arxiv.org/abs/2509.06216 (LoopScript: declarative agent workflow)
- *Dynamics of Agentic Loops* — https://arxiv.org/html/2512.10350v1 (contraction vs. divergence; a geometric theory)
- *DALIA* — https://arxiv.org/pdf/2601.17435 (a declarative layer connecting goals, capabilities, execution)
- Ancestors: ReAct (Yao et al., 2022), Reflexion (Shinn et al., 2023)

**The program layer in practice (orchestration frameworks)**
- LangGraph — graph / state machine, the production default for stateful flows
- CrewAI — role-based crews
- OpenAI Agents SDK — explicit handoffs
- Google ADK — hierarchical agent trees
- Anthropic Claude Agent SDK — hooks, subagents, MCP, skills
- Protocols: MCP + A2A

## A note you can use on camera

In Kashmir Shaivism, *spanda* is the primordial pulse — the recurring vibration
out of which form arises. The agent loop is a spanda: a bare oscillation that
does nothing until a higher structure organizes it into something that means.
The whole repo is about that higher structure. (Optional flavor — drop it if the
audience is pure engineering.)
