---
name: post
description: Post a finished vertical video to the user's Instagram page as a normal reel, now or scheduled. Use when the user says post, publish, upload, or schedule a reel.
---

# Post a reel

Posting happens on THIS computer with the page's own session. Always get a clear YES first.

1. Need a session. If none, run **setup**.
2. Confirm the file, the caption file, and a cover. Show the user: the video, the caption text, and "normal reel". Get an explicit **yes**.
3. Set `PY="$HOME/.page-tool/venv/bin/python"` (Windows: `Scripts/python.exe`).
4. **Validate first:** `"$PY" "${CLAUDE_PLUGIN_ROOT}/page_tool.py" check <video>`. Fix problems before posting.
5. **Post now:**
   `"$PY" "${CLAUDE_PLUGIN_ROOT}/page_tool.py" post <video> --caption-file <caption.txt> --cover <cover.jpg>`
   **Or schedule** on this laptop (tell them it must be on and online at that time):
   `"$PY" "${CLAUDE_PLUGIN_ROOT}/page_tool.py" schedule <video> --caption-file <caption.txt> --cover <cover.jpg> --at "YYYY-MM-DD HH:MM"`
6. **Read the result:**
   - `{"ok": true}` -> posted; give the shortcode.
   - `error: login_required` or `challenge_required` -> tell them to reconnect / resolve in the Instagram app. Do not retry.
   - `error: uncertain` -> it MAY have posted. Tell them to check the app. **Never re-run automatically.**
7. This method is unofficial and against Instagram's rules; a page can be limited or banned. Do not call it safe. Default limit is 3 posts a day per page.
