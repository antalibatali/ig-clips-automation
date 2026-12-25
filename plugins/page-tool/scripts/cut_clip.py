"""Cut one vertical 1080x1920 clip with burned word captions.
Usage: cut_clip.py <video> <words.json> <start> <end> <out.mp4> [--no-captions]
Captions: 2-3 words at a time, centered low, white with black box (classic reel look)."""
import sys, json, subprocess, tempfile, os
from pathlib import Path

def ass_time(t):
    h=int(t//3600); m=int((t%3600)//60); s=t%60
    return f"{h:d}:{m:02d}:{s:05.2f}"

def build_ass(words, start, end, path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap, Arial, 74, &H00FFFFFF, &H00000000, &H96000000, 1, 3, 6, 0, 2, 80, 80, 300, 1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    chunks=[]; cur=[]
    for w in words:
        if w["start"]>=start and w["end"]<=end+0.05:
            cur.append(w)
            if len(cur)>=3 or w["text"].endswith((".","!","?",",")):
                chunks.append(cur); cur=[]
    if cur: chunks.append(cur)
    lines=[]
    for c in chunks:
        a=ass_time(max(0,c[0]["start"]-start)); b=ass_time(max(0,c[-1]["end"]-start))
        txt=" ".join(x["text"] for x in c).upper().replace("{","").replace("}","")
        lines.append(f"Dialogue: 0,{a},{b},Cap,,0,0,0,,{txt}")
    Path(path).write_text(head+"\n".join(lines)+"\n")

def run(video, words_json, start, end, out, captions=True):
    start=float(start); end=float(end)
    vf=("crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,setsar=1")
    ass=None
    if captions and words_json and os.path.exists(words_json):
        data=json.load(open(words_json)); ass=tempfile.mktemp(suffix=".ass")
        build_ass(data["words"], start, end, ass)
        esc = ass.replace("\\","/").replace(":","\\:")
        vf += f",subtitles='{esc}'"
    cmd=["ffmpeg","-v","error","-y","-ss",str(start),"-to",str(end),"-i",video,
         "-vf",vf,"-r","30","-c:v","libx264","-preset","medium","-crf","20",
         "-c:a","aac","-b:a","128k","-movflags","+faststart",out]
    subprocess.run(cmd, check=True)
    if ass and os.path.exists(ass): os.remove(ass)
    print("wrote", out)

if __name__=="__main__":
    a=sys.argv
    run(a[1],a[2],a[3],a[4],a[5], captions="--no-captions" not in a)
