# Guide

Everything runs on your computer. You need the free Claude Code app, or just a browser for the web version.

## 1. Install
In Claude Code:
```
/plugin marketplace add antalibatali/ig-clips-automation
/plugin install page-tool
```
Say **"set up my page"**. It installs Python and ffmpeg if needed (it asks first).

## 2. Connect the page
Setup opens a hidden prompt in your own terminal (or the Settings page in the web version). Enter:
- **Instagram session id** — on a computer browser, log in to the page, open DevTools (F12) > Application > Cookies > https://instagram.com > copy the value of **sessionid**.
- **Proxy** — only if you were given one.

It shows the connected @username. Check it is the right page.

## 3. Make clips
Say **"make clips from <path to your video>"**. It transcribes, picks the best moments, and cuts vertical clips with captions into `~/.page-tool/videos`.

## 4. Post
Say **"post this clip"**. Review the video and caption, say yes, and it posts. Or **"schedule it for tomorrow 18:00"** (your computer must be on and online then).

## If Instagram logs you out
Just **connect again** (setup / Settings) with a fresh session id.

## Update
```
/plugin update page-tool
```

## Note
This posts through an unofficial method against Instagram's rules; a page could be limited or banned. Post a few times a day at most.
