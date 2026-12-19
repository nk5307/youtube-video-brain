import os
import math
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

EMBED_MODEL = "gemini-embedding-2"   # keep the name in one place

def embed(texts):
    vectors = []
    for t in texts:
        result = client.models.embed_content(
            model=EMBED_MODEL,
            contents=f"task: sentence similarity | query: {t}",
        )
        vectors.append(result.embeddings[0].values)
    return vectors

def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    len_a = math.sqrt(sum(x * x for x in a))
    len_b = math.sqrt(sum(y * y for y in b))
    return dot / (len_a * len_b)

if __name__ == "__main__":
    sentences = [
        "The cat sat on the sofa",
        "A kitten is resting on the couch",
        "Quarterly revenue grew by ten percent",
        "Stock prices rose after the earnings report",
    ]

    vectors = embed(sentences)
    print("number of vectors:", len(vectors))
    print("numbers per vector:", len(vectors[0]))
    print("first 5 numbers:", vectors[0][:5], "\n")

    for i in range(len(sentences)):
        for j in range(i + 1, len(sentences)):
            score = cosine_similarity(vectors[i], vectors[j])
            print(f"{score:.3f}  {sentences[i]!r}  vs  {sentences[j]!r}")