def chunk_transcript(pieces, chunk_words=120, overlap_words=30):
    chunks = []
    i = 0
    while i < len(pieces):
        # 1. grow the chunk until it has enough words
        word_count = 0
        j = i
        while j < len(pieces) and word_count < chunk_words:
            word_count += len(pieces[j]["text"].split())
            j += 1

        # 2. save the chunk, remembering when it starts in the video
        text = " ".join(p["text"].replace("\n", " ") for p in pieces[i:j])
        chunks.append({"text": text, "start": pieces[i]["start"]})

        if j >= len(pieces):   # reached the end
            break

        # 3. step back so the next chunk overlaps this one
        back_words = 0
        k = j
        while k > i + 1 and back_words < overlap_words:
            k -= 1
            back_words += len(pieces[k]["text"].split())
        i = k

    return chunks


if __name__ == "__main__":
    from transcript import get_transcript

    url = input("Paste a YouTube link: ")
    chunks = chunk_transcript(get_transcript(url))
    print(f"Made {len(chunks)} chunks\n")
    for n, c in enumerate(chunks[:3]):
        print(f"--- chunk {n} (starts at {c['start']}s, {len(c['text'].split())} words) ---")
        print(c["text"], "\n")