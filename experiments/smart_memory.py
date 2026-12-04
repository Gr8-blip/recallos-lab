import numpy as np
from sentence_transformers import SentenceTransformer
from sentence_transformers import util

model = SentenceTransformer("all-MiniLM-L6-v2")


class SmartMemoryGatekeeper:
    def __init__(self, novelty_threshold=0.75):
        self.memories = []
        self.novelty_threshold = novelty_threshold

    def extract_and_store(self, user_msg, context_tag, outcome_signal=None):
        if outcome_signal == "failed":
            return "Rejected: failed outcome"

        if len(user_msg.split()) < 4 and outcome_signal != "verified":
            return "Rejected: low-information message"

        userq_embedding = model.encode(user_msg)

        for mem in self.memories:
            similarity = util.cos_sim(userq_embedding, mem["embedding"]).item()

            if similarity > self.novelty_threshold and mem["context"] == context_tag:
                return "Rejected: duplicate memory"

        trust = 0.95 if outcome_signal == "verified" else 0.50

        self.memories.append({
            "text": user_msg,
            "context": context_tag,
            "trust": trust,
            "embedding": userq_embedding
        })

        return "Memory stored successfully"

    
    def retrieve(self, query, current_context, min_sim=0.35):
        q_embedding = model.encode(query)

        compatible_memories = []
        context_mismatches = []

        for mem in self.memories:
            similarity = util.cos_sim(q_embedding, mem["embedding"]).item()

            if similarity < min_sim:
                continue

            if mem["context"] == current_context:
                compatible_memories.append({
                    **mem,
                    "similarity": similarity
                })

            else:
                context_mismatches.append({
                    **mem,
                    "similarity": similarity
                })
        
        compatible_memories.sort(
            key=lambda x: x["similarity"],
            reverse=True
        )

        return {
            "compatible": compatible_memories,
            "context_mismatches": context_mismatches
        }

gatekeeper = SmartMemoryGatekeeper()

test_memories = [
    (
        "Use Polars to process large CSV datasets efficiently",
        "data_science"
    ),
    (
        "Use environment variables to configure API keys in production deployments",
        "production_deploy"
    ),
    (
        "Use Django REST Framework serializers to validate incoming API data",
        "django_api"
    ),
    (
        "Use a .env file to manage API keys during local Django development",
        "local_development"
    ),
    (
        "Use NumPy arrays for numerical computations and matrix operations",
        "data_science"
    ),
    (
        "Use database indexes to speed up frequently executed queries",
        "database_optimization"
    ),
    (
        "Use Django REST Framework serializers to validate incoming API payloads",
        "django_api"
    )
]

for text, context in test_memories:
    print(
        gatekeeper.extract_and_store(
            text,
            context,
            outcome_signal="verified"
        )
    )


results = gatekeeper.retrieve(
    "How should I manage API keys in my Django application?",
    "local_development"
)

print("COMPATIBLE:")
for mem in results["compatible"]:
    print(mem["text"], mem["similarity"])

print("\nCONTEXT MISMATCHES:")
for mem in results["context_mismatches"]:
    print(mem["text"], mem["similarity"])

# discoveries and approach in experiment_notes: smart_memory.md