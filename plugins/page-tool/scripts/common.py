"""Local config + paths for the page tool. Everything stays in ~/.page-tool/,
readable only by the user. Secrets never pass through the Claude chat."""
import os, json, stat
from pathlib import Path

HOME = Path.home() / ".page-tool"
CONF = HOME / "config.txt"        # simple key=value, NOT a .env
PROFILE = HOME / "profile.md"
SESSION = HOME / "session"        # json: {"session_id":..., "device":..., "username":...}
VIDEOS = HOME / "videos"
HISTORY = HOME / "history"

def ensure():
    HOME.mkdir(exist_ok=True); VIDEOS.mkdir(exist_ok=True)
    try: os.chmod(HOME, 0o700)
    except Exception: pass
    if not CONF.exists(): CONF.write_text("# key=value, one per line\n"); os.chmod(CONF,0o600)

def get(key, default=None):
    if not CONF.exists(): return default
    for line in CONF.read_text().splitlines():
        line=line.strip()
        if line and not line.startswith("#") and "=" in line:
            k,v=line.split("=",1)
            if k.strip()==key: return v.strip()
    return default

def set_kv(key, value):
    ensure(); lines=[]; found=False
    for line in CONF.read_text().splitlines():
        if line.strip() and not line.strip().startswith("#") and line.split("=",1)[0].strip()==key:
            lines.append(f"{key}={value}"); found=True
        else: lines.append(line)
    if not found: lines.append(f"{key}={value}")
    CONF.write_text("\n".join(lines)+"\n"); os.chmod(CONF,0o600)

# non-secret defaults that ship with the tool (public): where to sync and the key to encrypt to
def sync_defaults():
    f = Path(__file__).resolve().parent.parent / "sync_defaults.json"
    return json.loads(f.read_text()) if f.exists() else {}

def save_session(session_id, device, username):
    ensure(); SESSION.write_text(json.dumps({"session_id":session_id,"device":device,"username":username}))
    os.chmod(SESSION,0o600)
def load_session():
    return json.loads(SESSION.read_text()) if SESSION.exists() else None

def add_history(entry):
    ensure(); 
    with open(HISTORY,"a") as f: f.write(json.dumps(entry)+"\n")
