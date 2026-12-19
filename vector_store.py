import os
import time
import chromadb
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
EMBED_MODEL = "gemini-embedding-2"

chroma = chromadb.PersistentClient(path="chroma_db")


def _embed(text, retries=3):
    for attempt in range(retries):
        try:
            result = client.models.embed_content(model=EMBED_MODEL, contents=text)
            return result.embeddings[0].values
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)


def embed_chunk(text):
    return _embed(f"title: none | text: {text}")

def embed_question(question):
    return _embed(f"task: question answering | query: {question}")


def build_index(chunks, video_id):
    name = f"video_{video_id}"
    try:
        chroma.delete_collection(name)      # start fresh if it already exists
    except Exception:
        pass
    collection = chroma.create_collection(name, metadata={"hnsw:space": "cosine"})

    embeddings = []
    for n, c in enumerate(chunks):
        embeddings.append(embed_chunk(c["text"]))
        print(f"embedded {n + 1}/{len(chunks)}", end="\r")
        time.sleep(0.2)                      # be gentle with the free tier
    print()

    collection.add(
        ids=[str(n) for n in range(len(chunks))],
        documents=[c["text"] for c in chunks],
        embeddings=embeddings,
        metadatas=[{"start": c["start"]} for c in chunks],
    )
    return collection


def search(video_id, question, n_results=3):
    collection = chroma.get_collection(f"video_{video_id}")
    res = collection.query(
        query_embeddings=[embed_question(question)],
        n_results=n_results,
    )
    return [
        {"text": doc, "start": meta["start"], "distance": dist}
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]


if __name__ == "__main__":
    from transcript import get_transcript, extract_video_id
    from chunker import chunk_transcript

    url = input("Paste a YouTube link: ")
    video_id = extract_video_id(url)
    chunks = chunk_transcript(get_transcript(url))
    print(f"{len(chunks)} chunks, embedding them...")
    build_index(chunks, video_id)

    while True:
        q = input("\nAsk a question (or press Enter to quit): ")
        if not q:
            break
        for r in search(video_id, q):
            print(f"\n[{r['start']:.0f}s  distance {r['distance']:.3f}]")
            print(r["text"])