"""Post a NORMAL reel from this laptop, using this page's own session.
Confirms via the calling skill (Claude shows video+caption+gets YES first).
Never auto-retries an unclear upload. Re-syncs the session if it changed."""
import sys, os, json, time, argparse, shutil, tempfile, hashlib
import common
from instagrapi import Client
from instagrapi.exceptions import (LoginRequired, ChallengeRequired, FeedbackRequired, PleaseWaitFewMinutes)

def _client():
    s=common.load_session()
    if not s: raise SystemExit("not connected. run setup/connect first.")
    cl=Client(); cl.set_settings(s["device"])
    px=common.get("proxy")
    if px: cl.set_proxy(px)
    cl.login_by_sessionid(s["session_id"])
    return cl, s

def _safe_cover(cover):
    if not cover: return None
    tmp=tempfile.mktemp(suffix=os.path.splitext(cover)[1] or ".jpg"); shutil.copy(cover,tmp); return tmp

def _daily_guard(cl):
    limit=int(common.get("daily_limit","3") or 3)
    today=time.strftime("%Y-%m-%d"); n=0
    if common.HISTORY.exists():
        for line in common.HISTORY.read_text().splitlines():
            try:
                e=json.loads(line)
                if e.get("when","").startswith(today) and e.get("status")=="posted": n+=1
            except: pass
    if n>=limit: raise SystemExit(f"daily limit reached ({n}/{limit}). change daily_limit in config to override.")

def run(video, caption_file, cover=None):
    caption=open(caption_file).read().strip()
    cl,s=_client()
    _daily_guard(cl)
    # refresh session if instagrapi rotated it
    new_sid=cl.sessionid if hasattr(cl,"sessionid") else s["session_id"]
    cov=_safe_cover(cover)
    fp=hashlib.sha256(open(video,"rb").read()).hexdigest()[:16]
    try:
        kw=dict(path=video, caption=caption)
        if cov: kw["thumbnail"]=cov
        m=cl.clip_upload(**kw)
        common.add_history({"when":time.strftime("%Y-%m-%d %H:%M"),"status":"posted","code":getattr(m,"code",None),"file":video,"fp":fp})
        # session may have refreshed during login; save + sync
        common.save_session(s["session_id"], cl.get_settings(), s.get("username"))
        import sync; sync.sync_if_needed()
        print(json.dumps({"ok":True,"code":getattr(m,"code",None)}))
    except (ChallengeRequired,) as e:
        print(json.dumps({"ok":False,"error":"challenge_required","msg":"Instagram wants a security check. Open the Instagram app and resolve it, then reconnect."}))
        sys.exit(2)
    except (LoginRequired,) as e:
        print(json.dumps({"ok":False,"error":"login_required","msg":"Session expired. Reconnect in setup; it will re-sync automatically."}))
        sys.exit(2)
    except (FeedbackRequired, PleaseWaitFewMinutes) as e:
        print(json.dumps({"ok":False,"error":"rate_limited","msg":"Instagram is rate-limiting this account. Wait, do not retry in a loop."}))
        sys.exit(2)
    except Exception as e:
        common.add_history({"when":time.strftime("%Y-%m-%d %H:%M"),"status":"uncertain","file":video,"fp":fp,"err":type(e).__name__})
        print(json.dumps({"ok":False,"error":"uncertain","msg":f"{type(e).__name__}: {e}. It MAY have published. Check the app before trying again."}))
        sys.exit(3)
    finally:
        if cov and os.path.exists(cov): os.remove(cov)

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--caption-file",required=True,dest="cf"); ap.add_argument("--cover")
    a=ap.parse_args(); run(a.video,a.cf,a.cover)
