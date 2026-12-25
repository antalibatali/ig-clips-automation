"""Transcribe a video to word-level segments JSON. Cross-platform (faster-whisper).
Usage: transcribe.py <video> <out.json> [model]"""
import sys, json
from faster_whisper import WhisperModel

def run(video, out, model="base"):
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segments, info = m.transcribe(video, word_timestamps=True)
    words=[]
    for s in segments:
        for w in (s.words or []):
            words.append({"start": round(w.start,2), "end": round(w.end,2), "text": w.word.strip()})
    json.dump({"language": info.language, "words": words}, open(out,"w"))
    print(f"transcribed {len(words)} words -> {out}")

if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv)>3 else "base")
