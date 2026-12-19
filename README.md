# 🧠 YouTube Video Brain

Paste a YouTube link, and ask questions about the video. The app reads the transcript, finds the parts that matter for your question, and answers using only what was said in the video.

![App screenshot](screenshot.png)

## How it works

This is a RAG (retrieval-augmented generation) pipeline:

```
YouTube link → transcript → chunks → embeddings → Chroma vector database
                                                          ↓
      question → embedding → closest chunks → Gemini writes a grounded answer
```

1. **Transcript:** fetches the video's captions with `youtube-transcript-api`
2. **Chunking:** groups the caption fragments into overlapping chunks of about 120 words, keeping each chunk's start time
3. **Embeddings:** turns each chunk into a vector with the Gemini embedding model
4. **Vector store:** saves the vectors in a local ChromaDB database, one collection per video
5. **Retrieval:** embeds the question and finds the 4 closest chunks
6. **Answer:** sends those chunks and the question to Gemini, which answers using only that context and says so when the answer isn't in the video

Videos that were processed once are saved, so asking again doesn't re-embed anything.

## Tech stack

- Python
- Streamlit for the chat interface
- Google Gemini API (`google-genai`) for embeddings and answers
- ChromaDB as the vector database
- `youtube-transcript-api` for transcripts

## Project structure

```
app.py            # Streamlit chat interface
transcript.py     # Extracts the video ID and fetches the transcript
chunker.py        # Splits the transcript into overlapping chunks
vector_store.py   # Embeddings, Chroma storage and similarity search
rag.py            # Builds the prompt and gets the grounded answer
requirements.txt  # Dependencies
```

## Run it locally

```bash
git clone https://github.com/nk5307/youtube-video-brain.git
cd youtube-video-brain
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

Create a `.env` file with a free key from Google AI Studio:

```
GEMINI_API_KEY=your_key_here
```

Then start the app:

```bash
streamlit run app.py
```

Paste a link to a video that has captions, click **Process video**, and start asking questions.

## Challenges and what I learned

- **Chunk overlap matters.** Captions arrive as tiny fragments that cut sentences in half. Chunks that share about 30 words with their neighbors keep each idea whole, which I confirmed when a question matched the chunk that finished a sentence the previous chunk left dangling.
- **Embedding API behavior.** The embedding model treated a list of texts as one piece of content and returned a single combined vector. I fixed it by embedding each text with its own call and added retries with backoff for rate limits.
- **Similarity scores are relative.** Unrelated text still scored around 0.7 cosine similarity, so the ranking matters, not the absolute number.
- **A vector database always returns something.** Even an off-topic question returns the nearest chunks. The prompt tells the model to answer only from the excerpts and to say when the answer isn't there.
- **Streamlit reruns the script on every interaction.** The loaded video and chat history live in `st.session_state` so they survive reruns.
- **Model names change.** The embedding and chat model names are stored in single variables so a retired model is a one-line fix.

## Limitations

- Only works on videos with captions enabled
- Questions that need the whole video, like "summarize this", work poorly, because retrieval only sees the top few chunks
- Free-tier API rate limits slow down embedding long videos
- Don't use private or sensitive videos, since transcript text is sent to the Gemini API

## Future improvements

- Show source timestamps with each answer and link to that moment in the video
- A separate "Summarize" button that uses the full transcript
- A distance cutoff to reject off-topic questions
- A sidebar listing previously processed videos