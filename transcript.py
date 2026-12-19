from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi

def extract_video_id(url):
    parsed = urlparse(url)
    if parsed.hostname == "youtu.be":
        return parsed.path.lstrip("/")
    if parsed.hostname and "youtube.com" in parsed.hostname:
        return parse_qs(parsed.query).get("v", [None])[0]
    raise ValueError("That doesn't look like a YouTube link")

def get_transcript(url):
    video_id = extract_video_id(url)
    snippets = YouTubeTranscriptApi().fetch(video_id)
    return [{"text": s.text, "start": s.start} for s in snippets]

if __name__ == "__main__":
    url = input("Paste a YouTube link: ")
    pieces = get_transcript(url)
    print(f"Got {len(pieces)} pieces")
    for p in pieces[:5]:
        print(p)