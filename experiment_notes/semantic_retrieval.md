# Experiment 002: Semantic Retrieval Using Embeddings

**Date:** December 2026  
**Status:** Completed  
**Category:** Natural Language Processing / Information Retrieval

## 1. Objective

Explore how text embeddings can represent semantic meaning numerically and how cosine similarity can help retrieve relevant information from a collection of documents.

## 2. Hypothesis

Documents with similar meanings should have relatively similar vector representations, even when they don't share exactly the same words.

## 3. Implementation

- Generated vector representations of text using an embedding model.
- Stored the resulting vectors for comparison.
- Used cosine similarity to measure the relationship between a query vector and document vectors.
- Ranked documents according to their similarity scores.

## 4. Experiment

**Test query:**

"Describe the solar system."

**Observed results:**

| Retrieved document | Similarity |
|---|---:|
| The Earth revolves around the Sun. | 0.4657 |
| Plants require sunlight, water and carbon dioxide for photosynthesis. | 0.3608 |
| Chlorophyll absorbs light energy during photosynthesis. | 0.2958 |

## 5. Observations

- The system ranked the Earth-related statement highest.
- Documents discussing sunlight and photosynthesis also received similarity scores.
- Semantic retrieval can identify relationships beyond exact keyword matching.
- Similarity scores indicate vector similarity, not guaranteed factual relevance.

## 6. Conclusion

The experiment demonstrated how embeddings and cosine similarity can be combined to retrieve semantically related information.

Unlike traditional keyword-based approaches, embedding-based retrieval can capture relationships between words and concepts.

However, similarity alone doesn't guarantee that a retrieved document is relevant or factually useful.

## 7. Next Experiment

Investigate how retrieval quality changes with different embedding models and larger document collections.

---

**Key takeaway:** Embeddings allow text to be represented in a numerical space where semantic relationships can be explored mathematically.