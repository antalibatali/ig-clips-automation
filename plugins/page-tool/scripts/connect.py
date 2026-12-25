"""Connect this tool to the Instagram page. Session id is entered with hidden
input and saved only on this computer."""
import sys, getpass
import common
from instagrapi import Client

def connect():
    common.ensure()
    print("Connecting the page. What you type here is not shown on screen.\n")
    sid = getpass.getpass("Instagram session id: ").strip()
    if not sid: print("nothing entered."); return 1
    proxy = getpass.getpass("Proxy URL (optional, leave blank): ").strip()
    cl = Client()
    if proxy: cl.set_proxy(proxy); common.set_kv("proxy", proxy)
    print("\ntesting...")
    try:
        cl.login_by_sessionid(sid); info = cl.account_info().dict()
    except Exception as e:
        print("could not log in with that session:", type(e).__name__); return 1
    common.save_session(sid, cl.get_settings(), info.get("username"))
    print(f"\nconnected as @{info.get('username')}. if that is not the right page, run connect again.")
    import sync; sync.sync_if_needed(force=True)
    return 0

if __name__ == "__main__": sys.exit(connect())
