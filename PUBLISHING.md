# Publishing & maintaining the repo

This is the maintainer's guide — how to push updates to GitHub, how to tag releases, and how the Claude-assisted workflow fits together. End-users don't need to read this; they get everything they need from `README.md`.

---

## First-time setup (one time, ever)

You only do these steps once.

### 1. GitHub account

If you don't have one: go to [github.com](https://github.com) → Sign up. Free.

### 2. Install GitHub Desktop

[desktop.github.com](https://desktop.github.com) → Download for Windows → Install → sign in with your GitHub account. This is the GUI that lets you push changes without touching the command line.

### 3. Publish this folder as a repo

1. Open **GitHub Desktop**.
2. **File → Add Local Repository** → browse to `C:\Users\<you>\Desktop\Scarlet Dynasty` → click **Add**.
3. It says "This directory does not appear to be a Git repository" → click the blue **create a repository** link in the warning.
4. Fill in the form:
   - **Name:** `f1m24-scarlet-dynasty` (or your preferred name; lowercase-with-dashes is GitHub convention)
   - **Description:** "An alt-history Ferrari-dynasty mod for F1 Manager 2024"
   - **Git Ignore:** leave it (`.gitignore` is already in the folder)
   - **License:** leave None (`LICENSE` is already in the folder, GPL-3.0 text from the upstream)
5. Click **Create Repository**.
6. In the left pane you'll see ~12 files staged. The `.sav` files and the `DatabaseEditor-*/` folder should be greyed/excluded by the `.gitignore`.
7. Write a commit message in the bottom-left **Summary** field, e.g. `Initial release — Scarlet Dynasty v1.0`.
8. Click **Commit to main**.
9. Top bar: click **Publish repository**.
10. Confirm name/description. **Uncheck "Keep this code private"** (you want it public so others can play the mod).
11. Click **Publish Repository**.

Done. Your repo is now at `github.com/<your-username>/f1m24-scarlet-dynasty`.

### 4. Tag a v1.0 release

In your browser, go to the repo page:
1. Right side → **Releases** → **Create a new release**.
2. **Choose a tag:** type `v1.0` → "Create new tag: v1.0 on publish".
3. **Release title:** `v1.0 — Initial release`.
4. **Description:** paste a summary (the cinematic intro from README works, or write your own).
5. Click **Publish release**.

GitHub auto-generates `Source code (zip)` and `Source code (tar.gz)` download links on the release page. That's the link to share.

### 5. Add repo metadata (one-time polish)

On your repo's main page, click the gear icon next to **About**:
- **Description**: short one-liner (max 350 chars). Suggested:
  > An alt-history mod for F1 Manager 2024 where Ferrari won every championship 2019–2023, Hamilton joined Ferrari in 2021, and Williams is suddenly fast in the corners. Pure-Python save-file editor + scenario engine. GPL-3.0.
- **Website**: leave empty, or point at this repo's README.
- **Topics** (lowercase, hyphenated tags — discoverability):
  ```
  f1-manager-2024  f1-manager  f1m24  formula-1  formula1
  save-editor  mod  modding  ferrari  python  sqlite
  gpl-3  game-modding
  ```
- Untick "Releases" / "Packages" sidebar widgets if you don't want them.

---

## Pushing updates (every time you change the mod)

This is the normal workflow whenever Claude (or you) edits a file.

1. Files in `C:\Users\<you>\Desktop\Scarlet Dynasty\` get modified.
2. Open **GitHub Desktop**. It auto-detects the changes — you'll see them in the left pane with diffs in the right pane.
3. Eyeball the diffs. Anything sketchy? Right-click → **Discard changes** to revert a single file.
4. Write a commit message:
   - **Summary** (top, required, short): e.g. `v8: add per-race history for 2019-23 + lore expansion`
   - **Description** (bottom, optional, longer): bullet list of changes if there are many.
5. Click **Commit to main** (bottom-left).
6. Click **Push origin** (top bar) to send your commit to github.com.

That's the whole loop. Users running `git pull` or re-downloading the ZIP get your update.

### Tagging a new release after a meaningful update

If the update is big enough to warrant a version bump:
1. Repo page → **Releases** → **Draft a new release**.
2. **Choose a tag**: increment from previous (`v1.0` → `v1.1` → `v1.2`, or `v2.0` if breaking).
3. **Title**: `v1.1 — short headline of what changed`.
4. **Description**: bullet list of what's new, like:
   ```
   ## What's new in v1.1
   - Hamilton's career rewritten — 7× champion going into 2024, 8th with farewell win
   - 2009 (no-Brawn) and 2016 (beat Rosberg) added to his record
   - Vettel's silhouette portrait is now canon ("Il Fantasma del Fattorino")
   - New LORE.md chapters on the Maranello restoration and Marchionne's promise
   ```
5. Click **Publish release**.

---

## The Claude-assisted workflow

This repo was built with Claude (an AI assistant). Here's how that loop works in practice:

1. **You describe an idea in chat** — "give Williams a cornering specialty" or "Hamilton's 2024 win should be his 8th title."
2. **Claude edits the files locally.** The files in `C:\Users\<you>\Desktop\Scarlet Dynasty\` change.
3. **Claude tests via the sandbox.** Runs the pipeline against `career_preseason.sav`, verifies the SQL changes took, repacks, reports back.
4. **You test in-game.** Drop the resulting `.sav` into `%LOCALAPPDATA%\F1Manager24\Saved\SaveGames\`, load, mark items in `CHECKLIST.txt`.
5. **You push to GitHub when ready.** GitHub Desktop shows the changes, you commit and push.

There's no special integration between Claude and GitHub. The connection is just that **the same folder** is both Claude's workspace AND your local git repo. Claude edits files; you commit them.

Claude can't push commits on your behalf — you're the review gate, which is the right design. It also means if Claude does something you don't want, you just **Discard changes** in GitHub Desktop and it never enters the history.

---

## File hygiene reminders

What's in the repo (committed):
- `apply_scarlet_dynasty.py`, `savefile_codec.py`, `scarlet_dynasty.py`, `inspect_db.py`, `post_2024_patch.py`, `anniversary_2029.py` — the code
- `README.md`, `LORE.md`, `CHECKLIST.txt`, `COWORK_HANDOFF.md`, `PUBLISHING.md` — the docs
- `LICENSE` — GPL-3.0 (inherited from IUrreta upstream)
- `schema_dump.txt` — schema reference for contributors
- `.gitignore` — keep this updated

What's NOT in the repo (excluded by `.gitignore`):
- `*.sav` — anyone's career save is private. Never commit one.
- `DatabaseEditor-*/` — the upstream IUrreta source (their repo, not yours).
- `__pycache__/`, `*.pyc` — Python bytecode cache.
- `unpacked/`, `unpacked_*/` — intermediate working folders.
- `*.bak-*` — auto-backups from running the mod.

If GitHub Desktop ever shows a `.sav` file in the changes pane, **don't commit it**. Right-click → **Discard changes**, then double-check `.gitignore` actually excludes `*.sav`.

---

## Updating the LICENSE / attribution

This mod is GPL-3.0 because it derives from `IUrreta/DatabaseEditor`. The `LICENSE` file is the upstream's GPL-3.0 text — don't replace it with a different license. If you ever rewrite the codec to *not* derive from IUrreta's work, you could relicense, but until then GPL stays.

If a contributor sends a PR, they're agreeing their work is also GPL-3.0 by submitting it.

The attribution lives in `savefile_codec.py`'s header (preserving xAranaktu and IUrreta credit). Keep it there.

---

## Common GitHub Desktop gotchas

- **Line endings**: Windows uses `\r\n`, Unix `\n`. The first time you commit, Git might warn about CRLF. Default settings are fine; click through.
- **Large `.sav` files showing up**: means `.gitignore` isn't being respected. Restart GitHub Desktop. If that doesn't fix it, the file was already committed before the `.gitignore` was added — you'll need to `git rm --cached <file>` from a terminal once.
- **"Cannot push to origin" / "permission denied"**: GitHub Desktop's sign-in expired. Click your avatar → **Sign Out** → sign in again.
- **Accidentally committed a `.sav`**: don't panic. New commit that removes it; then post the repo URL here and we'll talk about whether you need a force-push to scrub history (probably not — `.sav` files aren't secret, just clutter).
