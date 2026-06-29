# Stage 1 — add the `if`

**Adds:** a verifier (pytest), a stop rule (exit when green), a feedback path
(hand failures back), and an iteration cap (a loop must be able to give up).
**Classical analogue:** `if` / backpressure.
**Lesson:** the verifier is the bottleneck, not the model. A model grading its
own homework gives itself an A — so the tests are the judge. This is the
smallest thing that deserves the name "loop engineering."
