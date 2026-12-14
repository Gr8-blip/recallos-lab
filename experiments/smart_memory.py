import numpy as np
from sentence_transformers import SentenceTransformer
from sentence_transformers import util

model = SentenceTransformer("all-MiniLM-L6-v2")


class SmartMemoryGatekeeper:
    def __init__(self, novelty_threshold=0.75):
        self.memories = []
        self.novelty_threshold = novelty_threshold

    def extract_and_store(self, user_msg, context_tag, outcome_signal=None):

        if len(user_msg.split()) < 4:
            return "Rejected: low-information message"

        userq_embedding = model.encode(user_msg)

        for mem in self.memories:
            similarity = util.cos_sim(userq_embedding, mem["embedding"]).item()

            if similarity > self.novelty_threshold and mem["context"] == context_tag:
                return "Rejected: duplicate memory"

        trust = 0.95 if outcome_signal == "verified" else 0.50

        if outcome_signal == "failed":
            self.memories.append({
                "text": user_msg,
                "context": context_tag,
                "trust": trust,
                "embedding": userq_embedding,
                "type": "misconception",
            })

            return "Memory stored as misconception"


        self.memories.append({
            "text": user_msg,
            "context": context_tag,
            "trust": trust,
            "embedding": userq_embedding,
            "type": "facts"
        })

        return "Memory stored successfully"

    
    def retrieve(self, query, current_context, min_sim=0.35):
        q_embedding = model.encode(query)

        compatible_memories = []
        context_mismatches = []

        for mem in self.memories:
            similarity = util.cos_sim(q_embedding, mem["embedding"]).item()
            score = similarity * mem["trust"]

            if similarity < min_sim:
                continue

            if mem["context"] == current_context:
                compatible_memories.append({
                    **mem,
                    "similarity": similarity,
                    "score": score
                })

            else:
                context_mismatches.append({
                    **mem,
                    "similarity": similarity,
                    "score": score
                })
        
        compatible_memories.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        return {
            "compatible": compatible_memories,
            "context_mismatches": context_mismatches
        }

# raise the dedup threshold ONLY for this test, so similar memories don't block each other
gatekeeper = SmartMemoryGatekeeper(novelty_threshold=0.95)

test_memories = [
    # (text, context, outcome_signal)
    ("Student correctly isolated x in 2x + 3 = 11 by subtracting 3 from both sides",
     "linear_equations", "verified"),
    ("Student seems to understand that you do the same operation on both sides of an equation",
     "linear_equations", None),
    ("Student solved a fraction addition problem using a common denominator",
     "fractions", "verified"),
    ("Student mixed up the order of operations in 3 + 4 * 2",
     "order_of_operations", "failed"),
    ("ok", "linear_equations", None),
    ("yes", "linear_equations", "verified"),
]

for text, context, signal in test_memories:
    print(gatekeeper.extract_and_store(text, context, outcome_signal=signal))

# Test 1: trust ranking
results = gatekeeper.retrieve(
    "How did the student do when solving for x in an equation?",
    "linear_equations"
)

print("\nCOMPATIBLE:")
for mem in results["compatible"]:
    print(f'{mem["text"][:60]}... sim={mem["similarity"]:.3f} trust={mem["trust"]} score={mem["score"]:.3f}')

print("\nCONTEXT MISMATCHES:")
for mem in results["context_mismatches"]:
    print(f'{mem["text"][:60]}... sim={mem["similarity"]:.3f} trust={mem["trust"]} score={mem["score"]:.3f}')

# Test 2: switch context
results = gatekeeper.retrieve("Does the student know how to add fractions?", "fractions")


# Experiment notes and approach documented in experiment_notes directory