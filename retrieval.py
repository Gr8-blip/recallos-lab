def tokenize(string):
    return string.lower().split()


def similarity(memory, question):
    memory_words = set(tokenize(memory))
    question_words = set(tokenize(question))

    shared = memory_words & question_words

    return len(shared)

print(tokenize("Gradient Descent is COOL"))

print(similarity(
    "I learned gradient descent",
    "How does gradient descent work"
))
