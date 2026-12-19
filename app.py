import streamlit as st

from transcript import get_transcript, extract_video_id
from chunker import chunk_transcript
from vector_store import build_index, chroma
from rag import answer_question

st.set_page_config(page_title="YouTube Video Brain", page_icon="🧠")
st.title("🧠 YouTube Video Brain")


def index_exists(video_id):
    try:
        return chroma.get_collection(f"video_{video_id}").count() > 0
    except Exception:
        return False


url = st.text_input("Paste a YouTube link")

if st.button("Process video"):
    try:
        video_id = extract_video_id(url)
        if not video_id:
            raise ValueError("Couldn't find a video ID in that link.")

        if index_exists(video_id):
            st.info("This video was processed before, using the saved index.")
        else:
            with st.spinner("Reading the transcript and building the index..."):
                chunks = chunk_transcript(get_transcript(url))
                build_index(chunks, video_id)

        st.session_state["video_id"] = video_id
        st.session_state["messages"] = []
    except Exception as e:
        st.error(f"Couldn't process that video: {e}")

if "video_id" in st.session_state:
    st.success("Ready. Ask anything about the video.")

    for m in st.session_state["messages"]:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    question = st.chat_input("Ask something about the video")
    if question:
        st.session_state["messages"].append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    answer, _ = answer_question(st.session_state["video_id"], question)
                except Exception as e:
                    answer = f"Something went wrong: {e}"
            st.write(answer)

        st.session_state["messages"].append({"role": "assistant", "content": answer})