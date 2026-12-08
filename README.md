# Klymb Claude AI Engineer Bootcamp: Starter Kit

Everything you need for the 10-day course: starter code, sample data and a self-check.

## Set up (Day 0)

1. Unzip this folder somewhere easy to find, for example `Documents/klymb-claude-starter`.
2. Open the folder in VS Code (File > Open Folder).
3. Open a terminal in VS Code (Terminal > New Terminal) and run:

   Windows:

   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

   Mac:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

4. Run `python check.py day0`. You're ready when every line says PASS. It shows **Mode: PRACTICE**.

## Practice mode (free) and Live mode

With no API key, everything runs in **practice mode**: a free, offline simulator built into this kit
(`klymb_practice.py`). Your code works exactly as it would with Claude, but the answers are pre-written
for the course data and token counts are estimates. Programs show a `[Practice mode` line so you always know.

To use real Claude (**Live mode**, recommended before Day 8): create a key at platform.claude.com,
copy `.env.example` to a new file named `.env`, and paste your key after `ANTHROPIC_API_KEY=`.
To go back to practice mode, delete the key from `.env`.

**Every time you come back:** open the folder in VS Code and activate `.venv` again (step 3, second line) before running anything. You'll see `(.venv)` at the start of the terminal line when it's active.

## How each day works

- Your task file is in the `dayNN` folder. Look for the lines that start with `# TODO`. The line under each TODO (`raise NotImplementedError(...)` or a line marked `# replace this line`) is where your code goes.
- Run every command from the main course folder (the one with `check.py` in it).
- When you're done, run `python check.py dayN` (for example `python check.py day3`).

## What's in the folder

| Folder or file | What it is |
| --- | --- |
| `common.py`, `config.py` | Shared helpers and settings. You don't need to edit them. |
| `klymb_practice.py` | The free practice-mode simulator. You don't need to edit it. |
| `check.py` | Checks your work for each day. |
| `day01` ... `day10` | Your task files, one folder per day. |
| `prompts/` | Prompt files for Day 3. |
| `data/` | Sample tickets, emails, receipts, a PDF, policies and claims (all fictional). |
| `out/` | Where your scripts save their results. |

## Common problems

| Problem | Fix |
| --- | --- |
| `python` is not recognised (Windows) | Reinstall Python and tick "Add python.exe to PATH". Then close and reopen VS Code. |
| `python` not found (Mac) | Use `python3` instead of `python`. |
| "running scripts is disabled" when activating on Windows | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, answer Y, then try again. |
| `ModuleNotFoundError: No module named 'anthropic'` | Your `.venv` isn't active. Activate it (see Set up), then try again. |
| I added a key but still see `[Practice mode` | The file must be named exactly `.env` and sit in the course folder. |
| `401` or `authentication_error` | Your key is wrong. Check `.env`: no spaces, no quotes, full key. |
| `credit balance is too low` | Add credit in the Claude Console (Billing). |
| `429` or `529` errors | Too many requests or the service is busy. Wait a minute and run again. |
| `NotImplementedError: Finish TODO 2` | You haven't filled in that TODO yet. |
| `KeyError` when loading a prompt file | Your prompt contains `{` or `}`. Only `{ticket}` may use curly brackets. |
