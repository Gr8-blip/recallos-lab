# Experiment 002: Trust-Weighted Memory + Misconception Tracking

**Project:** RecallOS (memory engine research for StudyBuddy)
**System:** SmartMemoryGatekeeper
**Version:** 1.1 (upgrade of v1.0 from Experiment 001)
**Status:** Prototype. First results on a small hand-made test. Not benchmarked yet.

---

## 1. What this experiment is about (plain version)

A memory system should not only ask *"is this memory related to the question?"*
It should also ask *"can I believe this memory?"*

v1.0 only answered the first question. v1.1 answers both, and it also stops
throwing away the most useful thing a tutor can remember: **what a student got wrong.**

## 2. Background

This builds on the experience-following research by Xiong et al. (ACL 2026),
*"How Memory Management Impacts LLM Agents."* Two ideas from that paper shaped v1.1:

- **Selective addition:** check the quality of a memory before saving it.
- **Evaluation as a free label:** later outcomes (like a quiz result) can tell you
  whether an earlier memory was good, without paying for an extra LLM call.

Experiment 001 (v1.0) used a write gate (filters + dedup) and a read gate
(context-compatible vs mismatched memories). It ranked results by similarity only.

## 3. What changed (v1.0 → v1.1)

| # | Change | v1.0 | v1.1 |
|---|---|---|---|
| 1 | **Ranking** | Sorted by similarity only | Sorted by `score = similarity × trust` (trust read from each memory) |
| 2 | **Failed outcomes** | Rejected and forgotten | Stored with `type = "misconception"` |
| 3 | **Memory types** | No type field | Every memory is a `fact` or a `misconception` |
| 4 | **Noise filter** | Verified messages skipped the filter | Filter applies to every message |
| 5 | **Retrieval output** | `similarity` only | `similarity`, `trust`, and `score` all returned, so ranking can be inspected |

## 4. Test setup

Hand-written StudyBuddy-style memories (no real student data), run through both versions.
This test used `novelty_threshold = 0.95` (default is 0.75) so the test memories would
not block each other through deduplication.

Inserts:

1. "Student correctly isolated x in 2x + 3 = 11 by subtracting 3 from both sides" (`linear_equations`, verified)
2. "Student seems to understand that you do the same operation on both sides of an equation" (`linear_equations`, no signal)
3. "Student solved a fraction addition problem using a common denominator" (`fractions`, verified)
4. "Student mixed up the order of operations in 3 + 4 * 2" (`order_of_operations`, failed)
5. "ok" (`linear_equations`, no signal)
6. "yes" (`linear_equations`, verified)

Query: *"How did the student do when solving for x in an equation?"*
Current context: `linear_equations`

## 5. Results

### 5.1 Trust changed the ranking

| Memory | Similarity | Trust | Score |
|---|---|---|---|
| Isolated x by subtracting 3 (verified) | 0.597 | 0.95 | **0.567** |
| "Seems to understand" same-operation idea (unverified) | 0.682 | 0.50 | **0.341** |

Ranked by similarity alone (v1.0), the **unverified** memory comes first (0.682 > 0.597).
Ranked by score (v1.1), the **verified** memory comes first (0.567 > 0.341).

This is the core result: a less similar but verified memory outranked a more
similar but unverified one.

### 5.2 Failed answers are now kept

| | Output |
|---|---|
| v1.0 | `Rejected: failed outcome` |
| v1.1 | `Memory stored as misconception` |

In v1.1 the order-of-operations mistake is retrievable. It appeared in the
context-mismatch bucket (similarity 0.434) because its context tag differs from
the query context.

### 5.3 A bug was found and fixed

In v1.0 the noise filter was written as "reject short messages unless verified."
That meant the one-word message `"yes"`, marked verified, was stored with the
highest trust (0.95) in the system.

| | Result for `"yes"` (verified) |
|---|---|
| v1.0 | `Memory stored successfully` (trust 0.95) |
| v1.1 | `Rejected: low-information message` |

**Lesson:** "verified" describes an *outcome*, not the *quality of the text*.
Outcome signals should not bypass content checks.

## 6. Design decision: how much trust does a misconception get?

Trust and type are two different things:

- **Trust** = how reliable the *evidence* is.
- **Type** = what the memory *says* about the student.

A failed quiz answer is directly observed, so the evidence is reliable.
**Decision:** misconceptions get the same trust as verified outcomes (0.95) and
are ranked together with all other memories, not in a separate bucket.

> **Pending re-run:** in the results above the misconception still had the default
> trust of 0.50 (score 0.217). With trust 0.95 the expected score is
> 0.434 × 0.95 ≈ 0.412. Fill in the real number after re-running.

**Why the type field matters:** when memories are passed to the AI tutor, they
should be labeled (`[MISCONCEPTION]`, `[VERIFIED]`) so a weak spot is never read
as a strength.

## 7. Limitations (read these before getting excited)

- **Tiny test:** 6 inserts and 1 query. This shows the mechanism works, not that it
  works at scale.
- **No cost benchmark yet:** nothing here proves lower LLM costs. That is the next experiment.
- **Trust values are hand-picked** (0.95 / 0.50), not calibrated.
- **Trust can outweigh relevance:** a verified memory from a different concept (fractions,
  score 0.461) scored higher than a relevant unverified one (0.341). The context
  buckets keep them apart for now, but the weighting needs tuning.
- **One failure is not always a misconception.** It could be a slip. Repeated failures
  should count for more than a one-off.
- **Context tags are still manual** and matched by exact string.
- **Stale misconceptions:** nothing yet marks a misconception as resolved once the
  student gets that concept right.

## 8. What's next

1. **Quiz feedback:** update the trust of memories tied to a concept when a quiz result arrives
   (using later outcomes as free quality labels).
2. **Evidence count:** when a duplicate arrives, increase a counter instead of discarding it.
3. **Resolve stale misconceptions** after later correct answers.
4. **Benchmark:** about 30 labeled messages, comparing three approaches:
   store everything, this gatekeeper, and LLM-extract-every-message.
   Measure cost, latency, and what each one gets right or wrong.
5. **Later (Phase 1.5): a "dreaming" style batch job** inspired by Anthropic's
   *The components of agent memory* (Nov 2026): periodic review of stored memories to merge
   duplicates, fix trust, and retire stale entries, with a change log so edits can be
   audited and undone.

## 9. Sources

- Xiong et al. (2026). *How Memory Management Impacts LLM Agents: An Empirical Study of
  Experience-Following Behavior.* ACL 2026. arXiv:2505.16067
- Anthropic Engineering (Nov 6, 2026). *The components of agent memory.*

---

**Experiment:** 002
**Compared against:** Experiment 001 (v1.0)