---
name: make-clips
description: Turn a long video (interview, podcast, stream, vlog) into short vertical 1080x1920 reels with burned-in captions. Use when the user wants clips, highlights, or short versions of a long video.
---

# Make clips

1. Make sure a session/profile exists; if not, run **setup** first (you can still clip without a session, but posting needs one).
2. Ask for the source video path if not given. Set `PY="$HOME/.page-tool/venv/bin/python"` (Windows: `.../Scripts/python.exe`).
3. **Transcribe:** `"$PY" "${CLAUDE_PLUGIN_ROOT}/scripts/transcribe.py" <video> /tmp/words.json base`
   (first run downloads the model; tell the user it may take a minute).
4. **Read** `/tmp/words.json` yourself and pick the best 2 to 5 moments, following `$HOME/.page-tool/profile.md` for topic and tone. Each clip should be a self-contained 15 to 60 second hook-to-payoff moment that starts on a strong line. Avoid mid-sentence starts.
5. For each chosen clip run:
   `"$PY" "${CLAUDE_PLUGIN_ROOT}/scripts/cut_clip.py" <video> /tmp/words.json <start> <end> "$HOME/.page-tool/videos/clip_N.mp4"`
6. **Check** each: `"$PY" "${CLAUDE_PLUGIN_ROOT}/scripts/checkvideo.py" "$HOME/.page-tool/videos/clip_N.mp4"` and look at a couple of frames for cut-off or overlapping text.
7. Make a cover for each: `"$PY" "${CLAUDE_PLUGIN_ROOT}/scripts/cover.py" <clip.mp4> <clip_cover.jpg> 1.0`
8. Show the user the clip list with start/end and a one-line reason each. Offer to write captions (**caption** skill) or post (**post** skill).

No paid APIs are used here. Rendering is local and works on Mac and Windows.
