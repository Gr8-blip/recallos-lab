import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

memories = [
    "I learned gradient descent by adjusting model weights",
    "Django is a Python framework for web development",
    "Neural networks learn patterns from training data",
    "Gradient descent reduces prediction errors during training"
]

vectorizer = TfidfVectorizer()
memory_vectors = vectorizer.fit_transform(memories)


def search_memory(question):
    question_vector = vectorizer.transform([question])
    scores = cosine_similarity(question_vector, memory_vectors)

    base_index = np.argmax(scores[0])

    if scores[0][base_index] == 0.0:
        return None

    return memories[base_index]


# print(search_memory("model weights"))
# print(search_memory("What is Django used for?"))
# print(search_memory("gradient descent errors"))
# print(search_memory("blalbsdasnaisa"))

