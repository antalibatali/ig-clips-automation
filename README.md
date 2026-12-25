# ig-clips-automation — page tool

A Claude Code plugin that runs on your own computer. It turns long videos into
vertical clips with captions, writes captions and covers, and posts reels to one
Instagram page. It works on Mac and Windows and does not need any server.

## Install (chat version)
In Claude Code:
```
/plugin marketplace add antalibatali/ig-clips-automation
/plugin install page-tool
```
Then say: **"set up my page"** and follow the steps.

## Web version
```
python plugins/page-tool/web/app.py
```
It prints a link for THIS computer only. Open it, go to Settings, connect, and use the buttons.

## What it does
- **make-clips**: long video in, short vertical clips with captions out
- **caption**: a caption and a cover for a finished clip
- **post**: publish a reel now, or schedule it on your computer

See **FRIEND-GUIDE.md** for the simple walk-through.

> Posting uses an unofficial method that is against Instagram's rules. A page can be
> limited or banned. Keep it light. Nothing here is endorsed by Instagram.
