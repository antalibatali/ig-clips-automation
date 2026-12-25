---
name: setup
description: First-time setup and connecting the Instagram page to this tool. Installs Python/ffmpeg if missing and connects the page with hidden input.
---

# Setup

Use this when the user installs the tool, says "connect", "set up", or when another skill reports no session.

## Steps
1. **Check tools** and tell the user what is missing:
   - `uv --version`. If missing: Mac/Linux `curl -LsSf https://astral.sh/uv/install.sh | sh`; Windows `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"`.
   - `ffmpeg -version`. If missing: Mac `brew install ffmpeg`; Windows `winget install Gyan.FFmpeg`; Linux `sudo apt install ffmpeg`. Explain before installing.
2. **Make the environment** (first run only):
   `uv venv "$HOME/.page-tool/venv" && uv pip install --python "$HOME/.page-tool/venv" -r "${CLAUDE_PLUGIN_ROOT}/requirements.txt"`
3. **Import the profile** you were given (`profile.md`), if any, to `$HOME/.page-tool/profile.md`.
4. **Connect.** Tell the user it asks for the session with hidden input, so nothing shows in this chat. They run in their own terminal:
   `"$HOME/.page-tool/venv/bin/python" "${CLAUDE_PLUGIN_ROOT}/page_tool.py" connect ; echo done "`
   (Windows: `"$HOME/.page-tool/venv/Scripts/python.exe" ...`)
   It asks for the **session id** (log in on a desktop browser, DevTools > Application > Cookies > instagram.com > copy `sessionid`) and an optional proxy.
5. It prints the connected **@username**. Ask the user to confirm it is the right page; if not, run connect again.
6. Never accept a session id in the chat. Only the hidden terminal prompt.
