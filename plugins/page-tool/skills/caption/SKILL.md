---
name: caption
description: Write an Instagram caption and make a cover image for a finished video, in the page's style. Use when the user wants a caption, description, hashtags, or a thumbnail/cover.
---

# Caption and cover

1. Read `$HOME/.page-tool/profile.md` for voice, topics, hashtag set and caption rules.
2. Watch/read the clip context (from make-clips, or ask what it is about).
3. Write a caption in that style: a strong first line (the hook), then 1 to 3 short lines, then the page's usual hashtags. No em dashes. Keep it the length the profile asks for.
4. Save it to a file next to the video, e.g. `$HOME/.page-tool/videos/clip_N_caption.txt`.
5. If there is no cover yet, make one: `"$HOME/.page-tool/venv/bin/python" "${CLAUDE_PLUGIN_ROOT}/page_tool.py" cover <clip.mp4> <clip_cover.jpg> <seconds>` (pick a clear frame).
6. Show the caption to the user and let them edit before posting.
