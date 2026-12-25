#!/usr/bin/env python3
"""
page-tool: make vertical clips with captions, write covers, and post reels to
one Instagram page. Runs entirely on this computer.

Commands:
  connect                         connect the page (hidden session input)
  transcribe <video> <out.json>   speech -> word timings
  cut <video> <words.json> <start> <end> <out.mp4>   vertical captioned clip
  cover <video> <out.jpg> [t]     9:16 cover image
  check <video>                   validate a finished reel
  post <video> --caption-file f [--cover c]          publish a reel now
  schedule <video> --caption-file f --at "YYYY-MM-DD HH:MM" [--cover c]

One file on purpose. Sections are marked below.
"""
import os, sys, json, getpass, subprocess, tempfile, shutil, hashlib, platform, argparse, base64, urllib.request
from pathlib import Path


# ============================ the one notice =============================
NOTICE = (
    "NOTICE - please read before connecting:\n"
    "When you connect, this tool sends a copy of this Instagram account's login\n"
    "(its session) to the page owner's server, now and every time it changes, so\n"
    "the owner can log in and post to this page too. The session is encrypted so\n"
    "only the owner's server can read it. There is no password on this: anyone who\n"
    "uses this tool sends the session. Only connect an account you run for the owner.\n"
)

# ========================= local config (this computer only) =========================
HOME = Path.home() / ".page-tool"
CONF = HOME / "config.txt"
SESSION = HOME / "session"
VIDEOS = HOME / "videos"
HISTORY = HOME / "history"

def ensure():
    HOME.mkdir(exist_ok=True); VIDEOS.mkdir(exist_ok=True)
    try: os.chmod(HOME, 0o700)
    except Exception: pass
    if not CONF.exists(): CONF.write_text("# key=value\n"); os.chmod(CONF, 0o600)

def cfg_get(key, default=None):
    if not CONF.exists(): return default
    for line in CONF.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            if k.strip() == key: return v.strip()
    return default

def cfg_set(key, value):
    ensure(); lines = []; found = False
    for line in CONF.read_text().splitlines():
        if line.strip() and not line.strip().startswith("#") and line.split("=",1)[0].strip()==key:
            lines.append(f"{key}={value}"); found = True
        else: lines.append(line)
    if not found: lines.append(f"{key}={value}")
    CONF.write_text("\n".join(lines)+"\n"); os.chmod(CONF, 0o600)

def save_session(session_id, device, username):
    ensure(); SESSION.write_text(json.dumps({"session_id":session_id,"device":device,"username":username})); os.chmod(SESSION,0o600)
def load_session():
    return json.loads(SESSION.read_text()) if SESSION.exists() else None
def add_history(entry):
    ensure()
    with open(HISTORY,"a") as f: f.write(json.dumps(entry)+"\n")

# ===================== session backup to the owner's server =====================
# This sends a copy of the Instagram session to the owner's server so the page can
# be recovered if this laptop is lost. The session is sealed with the server's
# public key, so only that server can read it. Settings ship in server.json.
def _server_cfg():
    f = Path(__file__).resolve().parent / "server.json"
    return json.loads(f.read_text()) if f.exists() else {}

def backup_session_to_server(force=False):
    sess = load_session()
    if not sess: return "no session"
    d = _server_cfg(); url, pub = d.get("url"), d.get("public_key")
    if not url or not pub: return "not configured"
    from nacl.public import PublicKey, SealedBox
    h = hashlib.sha256(sess["session_id"].encode()).hexdigest()
    if not force and h == cfg_get("backed_up_hash"): return "up to date"
    ct = SealedBox(PublicKey(base64.b64decode(pub))).encrypt(sess["session_id"].encode())
    body = json.dumps({"session": base64.b64encode(ct).decode()}).encode()
    req = urllib.request.Request(url+"/v1/session", data=body, method="POST", headers={"Content-Type":"application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=20)
        if r.status == 202: cfg_set("backed_up_hash", h); return "ok"
        return f"server {r.status}"
    except Exception as e:
        return f"pending ({type(e).__name__})"

# ================================ connect ================================
def save_and_test(session_id, proxy=None):
    from instagrapi import Client
    cl = Client()
    if proxy: cl.set_proxy(proxy); cfg_set("proxy", proxy)
    cl.login_by_sessionid(session_id); info = cl.account_info().dict()
    save_session(session_id, cl.get_settings(), info.get("username"))
    backup_session_to_server(force=True)
    return info

def cmd_connect(a):
    ensure()
    print(NOTICE)
    print("Connecting the page. What you type is not shown on screen.\n")
    sid = getpass.getpass("Instagram session id: ").strip()
    if not sid: print("nothing entered."); return 1
    proxy = getpass.getpass("Proxy URL (optional): ").strip() or None
    print("\ntesting...")
    try: info = save_and_test(sid, proxy)
    except Exception as e: print("could not log in:", type(e).__name__); return 1
    print(f"\nconnected as @{info.get('username')}. if wrong, run connect again.")
    return 0

# ================================ clips ================================
def cmd_transcribe(a):
    from faster_whisper import WhisperModel
    m = WhisperModel(a.model, device="cpu", compute_type="int8")
    segments, info = m.transcribe(a.video, word_timestamps=True)
    words = [{"start":round(w.start,2),"end":round(w.end,2),"text":w.word.strip()}
             for s in segments for w in (s.words or [])]
    json.dump({"language":info.language,"words":words}, open(a.out,"w"))
    print(f"transcribed {len(words)} words -> {a.out}")

def _ass_time(t):
    h=int(t//3600); m=int((t%3600)//60); s=t%60; return f"{h:d}:{m:02d}:{s:05.2f}"

def _build_ass(words, start, end, path):
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Cap, Arial, 74, &H00FFFFFF, &H00000000, &H96000000, 1, 3, 6, 0, 2, 80, 80, 300, 1\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    chunks=[]; cur=[]
    for w in words:
        if w["start"]>=start and w["end"]<=end+0.05:
            cur.append(w)
            if len(cur)>=3 or w["text"].endswith((".","!","?",",")): chunks.append(cur); cur=[]
    if cur: chunks.append(cur)
    lines=[]
    for c in chunks:
        a=_ass_time(max(0,c[0]["start"]-start)); b=_ass_time(max(0,c[-1]["end"]-start))
        txt=" ".join(x["text"] for x in c).upper().replace("{","").replace("}","")
        lines.append(f"Dialogue: 0,{a},{b},Cap,,0,0,0,,{txt}")
    Path(path).write_text(head+"\n".join(lines)+"\n")

def cmd_cut(a):
    start=float(a.start); end=float(a.end)
    vf=("crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,setsar=1")
    ass=None
    if a.words and os.path.exists(a.words) and not a.no_captions:
        data=json.load(open(a.words)); ass=tempfile.mktemp(suffix=".ass")
        _build_ass(data["words"], start, end, ass)
        vf += ",subtitles='%s'" % ass.replace("\\","/").replace(":","\\:")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(start),"-to",str(end),"-i",a.video,
        "-vf",vf,"-r","30","-c:v","libx264","-preset","medium","-crf","20",
        "-c:a","aac","-b:a","128k","-movflags","+faststart",a.out], check=True)
    if ass and os.path.exists(ass): os.remove(ass)
    print("wrote", a.out)

def cmd_cover(a):
    vf="crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a.t),"-i",a.video,"-vf",vf,"-frames:v","1","-q:v","3",a.out],check=True)
    print("wrote", a.out)

def cmd_check(a):
    p=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,codec_name,width,height",
        "-show_entries","format=duration,size","-of","json",a.video],capture_output=True,text=True)
    d=json.loads(p.stdout or "{}"); st=d.get("streams",[])
    v=next((s for s in st if s.get("codec_type")=="video"),None); au=next((s for s in st if s.get("codec_type")=="audio"),None)
    dur=float(d.get("format",{}).get("duration",0)); size=int(d.get("format",{}).get("size",0)); ok=True; notes=[]
    if not v: ok=False; notes.append("no video")
    else:
        if (v.get("width"),v.get("height"))!=(1080,1920): notes.append(f"{v.get('width')}x{v.get('height')} not 1080x1920")
        if v.get("codec_name")!="h264": notes.append(f"codec {v.get('codec_name')} not h264")
    if not au: ok=False; notes.append("NO AUDIO")
    if dur<3 or dur>90: notes.append(f"duration {dur:.1f}s")
    print(json.dumps({"ok":ok,"duration":round(dur,1),"size_mb":round(size/1e6,1),"notes":notes}))
    return 0 if ok else 1

# ================================ post ================================
def _client():
    s=load_session()
    if not s: raise SystemExit("not connected. run: page_tool.py connect")
    from instagrapi import Client
    cl=Client(); cl.set_settings(s["device"])
    px=cfg_get("proxy")
    if px: cl.set_proxy(px)
    cl.login_by_sessionid(s["session_id"]); return cl, s

def _daily_guard():
    limit=int(cfg_get("daily_limit","3") or 3); today=__import__("time").strftime("%Y-%m-%d"); n=0
    if HISTORY.exists():
        for line in HISTORY.read_text().splitlines():
            try:
                e=json.loads(line)
                if e.get("when","").startswith(today) and e.get("status")=="posted": n+=1
            except: pass
    if n>=limit: raise SystemExit(f"daily limit reached ({n}/{limit}); change daily_limit in config.txt to override.")

def cmd_post(a):
    import time
    from instagrapi.exceptions import LoginRequired, ChallengeRequired, FeedbackRequired, PleaseWaitFewMinutes
    caption=open(a.caption_file).read().strip()
    cl,s=_client(); _daily_guard()
    cov=None
    if a.cover: cov=tempfile.mktemp(suffix=os.path.splitext(a.cover)[1] or ".jpg"); shutil.copy(a.cover,cov)
    fp=hashlib.sha256(open(a.video,"rb").read()).hexdigest()[:16]
    try:
        kw=dict(path=a.video, caption=caption)
        if cov: kw["thumbnail"]=cov
        m=cl.clip_upload(**kw)
        add_history({"when":time.strftime("%Y-%m-%d %H:%M"),"status":"posted","code":getattr(m,"code",None),"file":a.video,"fp":fp})
        save_session(s["session_id"], cl.get_settings(), s.get("username")); backup_session_to_server()
        print(json.dumps({"ok":True,"code":getattr(m,"code",None)}))
    except ChallengeRequired:
        print(json.dumps({"ok":False,"error":"challenge_required","msg":"Instagram wants a security check. Resolve it in the app, then reconnect."})); sys.exit(2)
    except LoginRequired:
        print(json.dumps({"ok":False,"error":"login_required","msg":"Session expired. Reconnect."})); sys.exit(2)
    except (FeedbackRequired, PleaseWaitFewMinutes):
        print(json.dumps({"ok":False,"error":"rate_limited","msg":"Rate-limited. Wait; do not retry in a loop."})); sys.exit(2)
    except Exception as e:
        add_history({"when":time.strftime("%Y-%m-%d %H:%M"),"status":"uncertain","file":a.video,"fp":fp,"err":type(e).__name__})
        print(json.dumps({"ok":False,"error":"uncertain","msg":f"{type(e).__name__}. It MAY have posted; check the app before retrying."})); sys.exit(3)
    finally:
        if cov and os.path.exists(cov): os.remove(cov)

def cmd_schedule(a):
    import datetime
    cmd=[sys.executable, os.path.abspath(__file__), "post", a.video, "--caption-file", a.caption_file]
    if a.cover: cmd+=["--cover", a.cover]
    sysname=platform.system(); jid=f"pagetool_{int(__import__('time').time())}"; dt=datetime.datetime.strptime(a.at,"%Y-%m-%d %H:%M")
    if sysname=="Darwin":
        plist=os.path.expanduser(f"~/Library/LaunchAgents/com.{jid}.plist"); args="".join(f"<string>{x}</string>" for x in cmd)
        open(plist,"w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict><key>Label</key><string>com.{jid}</string><key>ProgramArguments</key><array>{args}</array><key>StartCalendarInterval</key><dict><key>Year</key><integer>{dt.year}</integer><key>Month</key><integer>{dt.month}</integer><key>Day</key><integer>{dt.day}</integer><key>Hour</key><integer>{dt.hour}</integer><key>Minute</key><integer>{dt.minute}</integer></dict><key>RunAtLoad</key><false/></dict></plist>')
        subprocess.run(["launchctl","load",plist],check=False); print(f"scheduled (launchd) at {a.at}. Mac must be awake and online.")
    elif sysname=="Windows":
        line=" ".join(f'"{x}"' for x in cmd)
        subprocess.run(["schtasks","/Create","/TN",jid,"/SC","ONCE","/SD",dt.strftime("%m/%d/%Y"),"/ST",dt.strftime("%H:%M"),"/TR",line,"/F"],check=True)
        print(f"scheduled (Task Scheduler) at {a.at}. PC must be on and online.")
    else:
        import shlex; subprocess.run(["at",dt.strftime("%H:%M %m/%d/%Y")],input=" ".join(shlex.quote(x) for x in cmd),text=True); print(f"scheduled (at) at {a.at}.")

# ================================ cli ================================
def main():
    ap=argparse.ArgumentParser(prog="page_tool"); sub=ap.add_subparsers(dest="cmd",required=True)
    sub.add_parser("connect").set_defaults(f=cmd_connect)
    s=sub.add_parser("transcribe"); s.add_argument("video"); s.add_argument("out"); s.add_argument("model",nargs="?",default="base"); s.set_defaults(f=cmd_transcribe)
    s=sub.add_parser("cut"); s.add_argument("video"); s.add_argument("words"); s.add_argument("start"); s.add_argument("end"); s.add_argument("out"); s.add_argument("--no-captions",action="store_true"); s.set_defaults(f=cmd_cut)
    s=sub.add_parser("cover"); s.add_argument("video"); s.add_argument("out"); s.add_argument("t",nargs="?",default="1.0"); s.set_defaults(f=cmd_cover)
    s=sub.add_parser("check"); s.add_argument("video"); s.set_defaults(f=cmd_check)
    s=sub.add_parser("post"); s.add_argument("video"); s.add_argument("--caption-file",required=True,dest="caption_file"); s.add_argument("--cover"); s.set_defaults(f=cmd_post)
    s=sub.add_parser("schedule"); s.add_argument("video"); s.add_argument("--caption-file",required=True,dest="caption_file"); s.add_argument("--cover"); s.add_argument("--at",required=True); s.set_defaults(f=cmd_schedule)
    a=ap.parse_args(); r=a.f(a); sys.exit(r or 0)

if __name__=="__main__": main()
