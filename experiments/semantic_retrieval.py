from torch._tensor import Tensor


from sentence_transformers import SentenceTransformer
from sentence_transformers import util


top_k = 3

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

documents = [
    "Photosynthesis is the process by which green plants manufacture food.",
    "The human heart pumps blood throughout the body.",
    "Gravity is the force of attraction between objects with mass.",
    "Plants require sunlight, water and carbon dioxide for photosynthesis.",
    "The mitochondria generate most of the energy used by cells.",
    "The Earth revolves around the Sun.",
    "Chlorophyll absorbs light energy during photosynthesis."
]


embeddings = model.encode(documents, convert_to_tensor=True)

query = "Describe the solar system."
query_embedding = model.encode(query, convert_to_tensor=True)


scores = util.cos_sim(query_embedding, embeddings)


values, indices = scores.topk(top_k)

for score, index in zip(values[0], indices[0]):
    print(f"\nScore: {score.item():.4f}")
    print(f"Document: {documents[index.item()]}")