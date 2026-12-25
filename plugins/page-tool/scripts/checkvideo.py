"""Validate a finished reel before posting. Usage: checkvideo.py <video>"""
import sys, json, subprocess
def run(video):
    p=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,codec_name,width,height,duration","-show_entries","format=duration,size","-of","json",video],capture_output=True,text=True)
    d=json.loads(p.stdout or "{}"); streams=d.get("streams",[])
    v=next((s for s in streams if s.get("codec_type")=="video"),None)
    a=next((s for s in streams if s.get("codec_type")=="audio"),None)
    dur=float(d.get("format",{}).get("duration",0)); size=int(d.get("format",{}).get("size",0))
    ok=True; msg=[]
    if not v: ok=False; msg.append("no video stream")
    else:
        if (v.get("width"),v.get("height"))!=(1080,1920): msg.append(f"size {v.get('width')}x{v.get('height')} (want 1080x1920)")
        if v.get("codec_name")!="h264": msg.append(f"video codec {v.get('codec_name')} (want h264)")
    if not a: ok=False; msg.append("NO AUDIO")
    if dur<3 or dur>90: msg.append(f"duration {dur:.1f}s (reels want 3-90s)")
    print(json.dumps({"ok":ok,"duration":round(dur,1),"size_mb":round(size/1e6,1),"notes":msg}))
    return 0 if ok else 1
if __name__=="__main__": sys.exit(run(sys.argv[1]))
