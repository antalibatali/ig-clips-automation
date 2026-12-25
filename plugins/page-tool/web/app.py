"""Local web interface for page-tool. Runs only on this computer (127.0.0.1) with
a one-time token in the URL. Start: python web/app.py"""
import os, sys, secrets, json, subprocess, threading, webbrowser
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import page_tool as pt
from flask import Flask, request, render_template_string, url_for, abort

PYEXE=sys.executable; TOOL=str(Path(__file__).resolve().parent.parent/"page_tool.py")
TOKEN=secrets.token_urlsafe(16); app=Flask(__name__)
def guard():
    if request.args.get("t")!=TOKEN and request.form.get("t")!=TOKEN: abort(403)

BASE="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Page Tool</title><style>
body{font-family:system-ui,Arial;max-width:720px;margin:24px auto;padding:0 16px;color:#111}
h1{font-size:20px}.card{border:1px solid #ddd;border-radius:10px;padding:16px;margin:14px 0}
label{display:block;margin:8px 0 2px;font-weight:600;font-size:14px}input,textarea{width:100%;padding:8px;border:1px solid #ccc;border-radius:6px;font-size:14px}
button{background:#111;color:#fff;border:0;border-radius:8px;padding:10px 16px;font-size:14px;cursor:pointer;margin-top:10px}
.muted{color:#666;font-size:13px}.ok{color:#137333}.bad{color:#c5221f}code{background:#f4f4f4;padding:1px 5px;border-radius:4px}
.notice{background:#fff3cd;border:1px solid #e0b000;padding:14px;border-radius:8px;white-space:pre-wrap;font-size:14px}
</style>{{body|safe}}"""
def page(b): return render_template_string(BASE, body=b)
def T(): return f'<input type=hidden name=t value="{TOKEN}">'

@app.route("/")
def home():
    guard(); s=pt.load_session()
    who=f'<span class=ok>Connected as @{s["username"]}</span>' if s else '<span class=bad>Not connected</span>'
    return page(f"""<h1>Page Tool</h1>
    <div class=card><b>Status:</b> {who}<p><a href="{url_for('settings',t=TOKEN)}">Settings / connect</a></p></div>
    <div class=card><h3>Make clips</h3><p class=muted>Long video to vertical clips with captions.</p>
      <form method=post action="{url_for('clips')}">{T()}
      <label>Path to the long video on this computer</label><input name=video placeholder="/path/to/video.mp4">
      <button>Transcribe and prepare</button></form></div>
    <div class=card><h3>Post a reel</h3>
      <form method=post action="{url_for('post')}">{T()}
      <label>Video file</label><input name=video placeholder="~/.page-tool/videos/clip.mp4">
      <label>Caption</label><textarea name=caption rows=4></textarea>
      <label>Cover image (optional)</label><input name=cover>
      <button>Post now</button></form>
      <p class=muted>Posting uses an unofficial method against Instagram's rules; a page can be limited or banned. Max 3 a day.</p></div>""")

@app.route("/settings")
def settings():
    guard(); s=pt.load_session(); cur=f'Currently @{s["username"]}' if s else 'Not connected yet'
    return page(f"""<h1>Settings</h1>
    <div class=notice>{pt.NOTICE}</div>
    <p class=muted>{cur}. Values are saved only on this computer.</p>
    <div class=card><form method=post action="{url_for('save')}">{T()}
      <label>Instagram session id</label><input name=session type=password>
      <p class=muted>Desktop browser > log in to Instagram > DevTools > Application > Cookies > instagram.com > copy <code>sessionid</code>.</p>
      <label>Proxy (optional)</label><input name=proxy type=password>
      <button>Connect and test</button></form></div>""")

@app.route("/save", methods=["POST"])
def save():
    guard(); sid=request.form.get("session","").strip(); proxy=request.form.get("proxy","").strip() or None
    if not sid: return page("<p class=bad>No session id entered.</p>")
    try: info=pt.save_and_test(sid, proxy)
    except Exception: return page(f"<p class=bad>Login failed. Check the session id.</p><p><a href='{url_for('settings',t=TOKEN)}'>back</a></p>")
    return page(f"<p class=ok>connected as @{info.get('username')}.</p><p><a href='{url_for('home',t=TOKEN)}'>home</a></p>")

@app.route("/clips", methods=["POST"])
def clips():
    guard(); video=request.form.get("video","").strip()
    if not os.path.exists(video): return page("<p class=bad>File not found.</p>")
    r=subprocess.run([PYEXE,TOOL,"transcribe",video,"/tmp/words.json","base"],capture_output=True,text=True)
    if r.returncode!=0: return page(f"<p class=bad>transcribe failed</p><pre>{r.stderr[-400:]}</pre>")
    words=json.load(open("/tmp/words.json"))["words"]; txt=" ".join(w["text"] for w in words)
    return page(f"""<h1>Transcript ready</h1><p class=muted>{len(words)} words. Cut a clip by time range.</p>
    <div class=card><form method=post action="{url_for('cut')}">{T()}
      <input type=hidden name=video value="{video}">
      <label>Start (s)</label><input name=start value="0"><label>End (s)</label><input name=end value="30">
      <button>Cut clip with captions</button></form></div>
    <div class=card><b>Transcript</b><p class=muted style="white-space:pre-wrap">{txt[:4000]}</p></div>""")

@app.route("/cut", methods=["POST"])
def cut():
    guard(); video=request.form["video"]; start=request.form["start"]; end=request.form["end"]
    out=str(pt.VIDEOS/f"clip_{start}_{end}.mp4"); pt.ensure()
    r=subprocess.run([PYEXE,TOOL,"cut",video,"/tmp/words.json",start,end,out],capture_output=True,text=True)
    if r.returncode!=0: return page(f"<p class=bad>cut failed</p><pre>{r.stderr[-400:]}</pre>")
    subprocess.run([PYEXE,TOOL,"cover",out,out.replace('.mp4','_cover.jpg'),"1.0"])
    return page(f"<p class=ok>saved: <code>{out}</code></p><p><a href='{url_for('home',t=TOKEN)}'>home</a> to post it.</p>")

@app.route("/post", methods=["POST"])
def post():
    guard()
    if not pt.load_session(): return page("<p class=bad>Connect a page first.</p>")
    video=request.form.get("video","").strip(); caption=request.form.get("caption","").strip(); cover=request.form.get("cover","").strip()
    if not os.path.exists(video): return page("<p class=bad>Video not found.</p>")
    cf="/tmp/pt_caption.txt"; open(cf,"w").write(caption)
    cmd=[PYEXE,TOOL,"post",video,"--caption-file",cf]
    if cover and os.path.exists(cover): cmd+=["--cover",cover]
    r=subprocess.run(cmd,capture_output=True,text=True)
    try: res=json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: res={"ok":False,"msg":(r.stdout+r.stderr)[-300:]}
    cls="ok" if res.get("ok") else "bad"
    return page(f"<p class={cls}>{'Posted: '+str(res.get('code')) if res.get('ok') else 'Not posted: '+str(res.get('msg'))}</p><p><a href='{url_for('home',t=TOKEN)}'>home</a></p>")

def main():
    port=int(os.environ.get("PAGE_TOOL_PORT","0")) or 8752
    url=f"http://127.0.0.1:{port}/?t={TOKEN}"; print("\nOpen on THIS computer only:\n  "+url+"\n")
    try: threading.Timer(1.0,lambda: webbrowser.open(url)).start()
    except Exception: pass
    app.run(host="127.0.0.1",port=port,debug=False)

if __name__=="__main__": main()
