from sentence_transformers import SentenceTransformer
from sentence_transformers import util

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

sentences = [
    "Django is a Python framework for web development",
    "Developers use Django to create websites",
    "Astronauts are exploring the Moon"
]

embeddings = model.encode(
    sentences,
    convert_to_tensor=True
)

similarity_matrix = util.cos_sim(
    embeddings,
    embeddings
)


print("\nSimilarity Matrix:\n")

for row in similarity_matrix:
    print([round(score.item(), 3) for score in row])