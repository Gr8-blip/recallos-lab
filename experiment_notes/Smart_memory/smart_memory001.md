# Experiment 001: Low-Cost Verified Memory Gatekeeper

**Version:** 1.0  
**Project:** RecallOS  
**Status:** Prototype — Initial Experiments Completed

---

## 1. Background & Core Discovery

Most conversational AI memory systems rely on importance scoring and semantic similarity during retrieval.

However, research on LLM agent memory, including Xiong et al. (2026), highlights an experience-following property: agents may reuse previous experiences when new prompts appear sufficiently similar.

This introduces three potential reliability problems:

1. **Error Propagation:** Saving a failed or flawed solution can cause an agent to repeatedly reuse that mistake in future tasks.
2. **Misaligned Experience Replay:** A rule that works in one environment (e.g., `.env` files during local development) may be retrieved in an incompatible environment (e.g., production deployment).
3. **Compute Bottleneck:** Using an LLM to evaluate and extract memories from every message introduces additional API costs and latency.

This experiment investigates whether a lightweight, locally executed memory gatekeeper can address these problems without requiring an external LLM API.

## 2. Hypothesis

> A lightweight, CPU-capable Memory Gatekeeper using heuristic filtering, outcome signals, semantic deduplication, and context-tag matching can reduce redundant memory storage, limit the retention of failed experiences, and prevent incompatible memories from being treated as applicable instructions — without external LLM API calls during extraction and retrieval.

## 3. System Architecture (v1.0)

SmartMemoryGatekeeper uses the local embedding model **`all-MiniLM-L6-v2`** and two primary processing stages.

### A. Write-Time Extraction Gate

Implemented through `extract_and_store()`.

**1. Outcome Filter**
- Immediately rejects memories flagged with `outcome_signal="failed"`.
- Prevents explicitly identified failed experiences from entering the reusable-memory store.

**2. Noise Filter**
- Rejects messages containing fewer than four words unless explicitly verified.
- Reduces the storage of short, low-information messages.

**3. Context-Aware Deduplication**
- Generates embeddings using `all-MiniLM-L6-v2`.
- Calculates cosine similarity against existing memories.
- Rejects potential duplicates when similarity exceeds `0.75` within the same context tag.

**4. Trust Assignment**
- Assigns a trust score of `0.95` to verified outcomes.
- Assigns `0.50` to other accepted memories.

*Note: These trust values are experimental heuristics, not calibrated probabilities.*

### B. Read-Time Retrieval Gate

Implemented through `retrieve()`.

**1. Semantic Candidate Retrieval**
- Encodes the incoming query.
- Calculates cosine similarity against stored memory embeddings.
- Uses `min_sim=0.35` as the initial retrieval threshold.

**2. Context Compatibility Check**

Retrieved candidates are separated into two groups:

- `compatible`: Memories whose context matches the current environment.
- `context_mismatches`: Semantically similar memories belonging to a different context.

This distinction helps prevent semantically relevant but environment-incompatible memories from being treated as directly applicable instructions.

**3. Similarity-Based Ranking**
- Compatible memories are sorted by similarity score in descending order.

## 4. Test Cases & Observed Results

### A. Write-Time Semantic Deduplication

**Input 1:**

> Use Django REST Framework serializers to validate incoming API data.

Context: `django_api`

Result: Stored successfully.

**Input 2:**

> Use Django REST Framework serializers to validate incoming API payloads.

Context: `django_api`

Result: Rejected — duplicate memory.

**Observation:**

The system identified two differently worded memories as sufficiently similar and rejected the second one.

This demonstrates initial semantic deduplication using local embeddings and cosine similarity, without an external LLM API call.

### B. Read-Time Misaligned Experience Replay

**Query:**

> How should I manage API keys in my Django application?

**Current context:** `local_development`

**Observed results:**

**Compatible memory returned:**

> Use a .env file to manage API keys during local Django development.

Similarity: `0.733`

**Context mismatch isolated:**

> Use environment variables to configure API keys in production deployments.

Similarity: `0.496`

**Another context mismatch:**

> Use Django REST Framework serializers to validate incoming API data.

Similarity: `0.494`

**Observation:**

The production API-key memory was semantically related to the query but belonged to a different environment.

Instead of placing it in the compatible results, the gatekeeper classified it separately.

This demonstrates the distinction between semantic relevance and context compatibility.

*Important: The retrieval method separates incompatible memories, but the calling agent must ensure that only appropriate memories are used as applicable instructions.*

## 5. Known Limitations

The v1.0 prototype has several limitations:

- **Manual Context Assignment:** `context_tag` is supplied manually rather than inferred automatically.
- **Manual Outcome Signals:** The system trusts the supplied `outcome_signal`; it does not independently verify whether an action succeeded.
- **Experimental Thresholds:** The novelty threshold (`0.75`) and retrieval threshold (`0.35`) have not been optimized through systematic evaluation.
- **Basic Trust Model:** Trust scores are assigned using fixed heuristic values.
- **Limited Retrieval Ranking:** Compatible memories are currently ranked by semantic similarity alone.
- **False Duplicate Risk:** Semantically related but complementary memories could potentially be rejected.
- **Basic Context Matching:** Context compatibility currently relies on exact string matching.

## 6. v2.0 Research Roadmap

The next iteration will investigate:

1. **Automatic Context Inference:** Infer context tags from conversational information rather than relying entirely on manual input.
2. **Improved Outcome Verification:** Introduce evidence-based outcome classification.
3. **Trust-Guided Retrieval:** Experiment with ranking memories using both similarity and trust.
4. **Smarter Deduplication:** Distinguish exact duplicates, semantic duplicates, complementary information, and contradictions.
5. **Context Hierarchies:** Explore compatibility between related contexts instead of relying exclusively on exact matches.
6. **Systematic Evaluation:** Compare the gatekeeper against a standard semantic-similarity memory baseline.

## 7. Research Metrics

Future experiments will evaluate:

| Metric | Purpose |
|---|---|
| Retrieval Precision | Measure how many retrieved memories are genuinely relevant. |
| Retrieval Coverage | Measure how many useful memories are successfully retrieved. |
| Context Accuracy | Evaluate whether memories are correctly classified by context. |
| Duplicate Rejection Rate | Measure the system's ability to identify redundant memories. |
| False Rejection Rate | Identify useful information incorrectly discarded as redundant. |
| API Cost Reduction | Measure external LLM API costs avoided against a defined baseline. |
| Retrieval Latency | Measure the computational cost of memory retrieval. |

## 8. Conclusion

RecallOS Experiment 01 establishes a working prototype of a lightweight memory gatekeeper.

The initial experiments demonstrate that locally generated embeddings, cosine similarity, heuristic filtering, and context tags can work together to control memory storage and retrieval.

The prototype also reveals an important limitation of pure semantic retrieval:

**A memory can be semantically relevant without being contextually appropriate.**

The next phase will investigate how to make memory extraction, verification, and retrieval more intelligent without introducing unnecessary computational overhead.

---

**Experiment:** 03
**System:** SmartMemoryGatekeeper  
**Version:** 1.0  
**Next:** RecallOS — Experiment 02