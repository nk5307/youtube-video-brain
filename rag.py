import os
import time
from dotenv import load_dotenv
from google import genai

from vector_store import search

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
CHAT_MODEL = "gemini-3.5-flash-lite"   # same one that worked in the meme app


def build_prompt(question, chunks):
    context = "\n\n".join(
        f"[Excerpt {n + 1}]\n{c['text']}" for n, c in enumerate(chunks)
    )
    return f"""You answer questions about a YouTube video using ONLY the transcript excerpts below.
If the excerpts do not contain the answer, reply exactly: "I couldn't find that in the video."
Do not use outside knowledge. Keep the answer short and clear.

Transcript excerpts:
{context}

Question: {question}"""


def answer_question(video_id, question, n_results=4):
    chunks = search(video_id, question, n_results)
    prompt = build_prompt(question, chunks)

    last_error = None
    for attempt in range(3):
        try:
            response = client.models.generate_content(model=CHAT_MODEL, contents=prompt)
            return response.text, chunks
        except Exception as e:
            last_error = e
            time.sleep(2 ** attempt)
    raise last_error


if __name__ == "__main__":
    from transcript import get_transcript, extract_video_id
    from chunker import chunk_transcript
    from vector_store import build_index, chroma

    url = input("Paste a YouTube link: ")
    video_id = extract_video_id(url)

    try:
        chroma.get_collection(f"video_{video_id}")
        print("Using the saved index, no need to embed again.")
    except Exception:
        print("Building the index...")
        build_index(chunk_transcript(get_transcript(url)), video_id)

    while True:
        q = input("\nAsk a question (or press Enter to quit): ")
        if not q:
            break
        answer, chunks = answer_question(video_id, q)
        print("\n" + answer)