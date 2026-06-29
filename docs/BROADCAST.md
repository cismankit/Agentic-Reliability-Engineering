# Broadcast kit

Drafts for the LinkedIn post and the YouTube video. Your voice: no hype, no
panic, just clarity. Edit freely.

---

## LinkedIn post (draft)

> Everyone's talking about **loop engineering** — designing the system that
> prompts your agent instead of prompting it yourself.
>
> Here's the part nobody's saying out loud:
>
> **The agent loop is a `while` loop. It's the `for`/`if`/`while` of AI systems
> — a control-flow primitive. And a primitive is not a program.**
>
> We spent decades climbing from loops to *programs*: functions, types,
> contracts, architecture. Agentic AI has the loop solid and the architecture
> missing. We named the loop before we named the program.
>
> So I built a repo that climbs that ladder one runnable stage at a time —
> bare loop → verifier → state → multi-agent contracts → declarative graph —
> and ends by pointing at the rung that still has no name.
>
> The empty room isn't single-agent coding loops (that's crowded). It's the
> program layer for *multiple* agents. That's where I'm building.
>
> Repo + roadmap in comments. If "the loop runs, but where's the architecture?"
> is your question too — let's talk.

*(First comment: the GitHub link. Pin it.)*

---

## YouTube video (60–90s structure, or expand to a long-form build log)

1. **Hook (10s).** "Everyone's talking about loop engineering. I want to show
   you why the loop is the easy part." Terminal on screen: the Ralph one-liner.
2. **Stage 0 (15s).** Run the bare loop. It declares victory — cut to the tests,
   still red. "This is a `while` loop. It has no idea if it's right."
3. **Stage 1 (20s).** Add the verifier. Run it. Watch it iterate, go green, halt.
   "The model didn't get smarter. We added the `if`. The verifier is the bottleneck."
4. **The turn (20s).** Show the ladder table. "Here's the thing — we have the
   primitive. We don't have the program. We named the loop before we named the
   architecture." 
5. **The destination (15s).** "And the interesting room is multi-agent — where
   'where's the program' stops being a metaphor. That's stages 3 to 5, and I'm
   building them in the open."
6. **CTA (10s).** "Repo's linked. If this is your question too, come build."

**Thumbnail idea:** left half `while:` in mono on dark navy; right half a clean
node-graph in cyan (#2DD3D3). Text: **THE LOOP ISN'T THE PROGRAM.**

---

## Series potential (each stage = one episode)

- Ep 1: The loop is a `while` (Stages 0–1) ← start here
- Ep 2: Context resets, state doesn't (Stage 2)
- Ep 3: Two agents and a contract (Stage 3) — first multi-agent episode
- Ep 4: Describe the loop, don't code it (Stage 4, LangGraph)
- Ep 5: The rung with no name (Stage 5) — the talk-magnet episode
