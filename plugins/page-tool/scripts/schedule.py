"""Schedule a reel on THIS laptop using the OS scheduler.
Mac -> launchd (launchctl), Windows -> schtasks, Linux -> 'at'.
The laptop must be on and online at that time."""
import sys, os, json, platform, subprocess, time, argparse, shlex
import common

def _cmd(video, cf, cover):
    py=sys.executable; here=os.path.dirname(os.path.abspath(__file__))
    c=[py, os.path.join(here,"post.py"), video, "--caption-file", cf]
    if cover: c+=["--cover",cover]
    return c

def schedule(video, cf, cover, at):   # at = "YYYY-MM-DD HH:MM" local laptop time
    cmd=_cmd(video,cf,cover); sysname=platform.system()
    jobid=f"pagetool_{int(time.time())}"
    if sysname=="Darwin":
        import datetime; dt=datetime.datetime.strptime(at,"%Y-%m-%d %H:%M")
        plist=os.path.expanduser(f"~/Library/LaunchAgents/com.{jobid}.plist")
        args="".join(f"<string>{a}</string>" for a in cmd)
        open(plist,"w").write(f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>com.{jobid}</string>
<key>ProgramArguments</key><array>{args}</array>
<key>StartCalendarInterval</key><dict>
<key>Year</key><integer>{dt.year}</integer><key>Month</key><integer>{dt.month}</integer>
<key>Day</key><integer>{dt.day}</integer><key>Hour</key><integer>{dt.hour}</integer><key>Minute</key><integer>{dt.minute}</integer></dict>
<key>RunAtLoad</key><false/></dict></plist>''')
        subprocess.run(["launchctl","load",plist],check=False)
        return f"scheduled (launchd) {jobid} at {at}. Mac must be awake and online."
    if sysname=="Windows":
        import datetime; dt=datetime.datetime.strptime(at,"%Y-%m-%d %H:%M")
        line=" ".join(f'"{a}"' for a in cmd)
        subprocess.run(["schtasks","/Create","/TN",jobid,"/SC","ONCE",
                        "/SD",dt.strftime("%m/%d/%Y"),"/ST",dt.strftime("%H:%M"),"/TR",line,"/F"],check=True)
        return f"scheduled (Task Scheduler) {jobid} at {at}. PC must be on and online."
    # linux / fallback
    import datetime; dt=datetime.datetime.strptime(at,"%Y-%m-%d %H:%M")
    p=subprocess.run(["at",dt.strftime("%H:%M %m/%d/%Y")],input=" ".join(shlex.quote(a) for a in cmd),text=True,capture_output=True)
    return f"scheduled (at) at {at}: {p.stderr.strip() or 'ok'}"

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--caption-file",required=True,dest="cf")
    ap.add_argument("--cover"); ap.add_argument("--at",required=True)
    a=ap.parse_args(); print(schedule(a.video,a.cf,a.cover,a.at))
