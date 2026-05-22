# Anthony Blog — Agent Guide

## Project Overview

A dual-component Python project:
1. **Flask blog app** (`app.py`) — Renders Markdown files from `posts/` as a browsable dashboard with per-post pages. Entirely self-contained (no templates directory — uses `render_template_string`).
2. **SEO/GEO bot** (`bot.py`) — Generates articles via DeepSeek-V4-Pro (OpenRouter API) and publishes them as private WordPress posts via REST API. Runs weekly via cron on the VPS.

## Essential Commands

| Action | Command |
|---|---|
| Run blog locally | `python app.py` |
| Run blog + browser launch | `python launch_blog.py` |
| Run blog (Windows double-click) | `RUN_BLOG.bat`, `START_BLOG.bat`, or `SIMPLE_LAUNCH.bat` |
| Install deps | `pip install -r requirements.txt` |
| Test app | `python TEST_APP.py` |
| Run bot | `python bot.py` (requires `.env` configured) |
| Deploy blog to VPS | `python deploy_blog.py --domain X --username Y` |
| Deploy bot to VPS | `python deploy_bot.py --setup-cron` |
| Diagnostic (Windows) | `DIAGNOSTIC.bat` |

## Code Organization

```
├── app.py                 # Flask blog: / (dashboard) and /post/<filename>
├── bot.py                 # SEO/GEO auto-blog generator → WordPress
├── requirements.txt       # flask, gunicorn, markdown
├── .env / .env.example    # API keys & Flask config
├── posts/
│   ├── post1.md           # Blog post files (Markdown)
│   └── post2.md
├── blog_post.md           # Tutorial doc (not rendered by app.py)
├── deploy_blog.py         # VPS deploy via venv, systemd, Nginx
├── deploy_bot.py          # Bot deploy including cron setup
├── launch_blog.py         # Starts Flask + auto-opens browser
├── launch_blog_fixed.py   # Improved version of above (debug=False, error handling)
├── TEST_APP.py            # Validates imports and get_posts() function
├── DIAGNOSTIC.bat         # Windows diagnostics (Python check, deps, syntax, 5s test)
├── RUN_BLOG.bat           # Windows launcher with venv creation
├── START_BLOG.bat         # Full Windows launcher with dependency check
├── SIMPLE_LAUNCH.bat      # Minimal Windows launcher
├── README.md              # Deployment guide (Flask blog)
├── DEPLOYMENT_GUIDE.md    # Deployment guide (bot)
├── LANCER_LE_BLOG.md      # Quick-start guide in French
└── AGENTS.md              # This file
```

## Application Architecture (Flask Blog)

- **No templates**: All HTML is inline f-string / `render_template_string` in `app.py`.
- **Posts source**: `posts/*.md` files read on every request (no caching).
- **Title extraction**: First `# Heading` in each `.md` file. Falls back to filename if missing.
- **Excerpts**: First 200 chars of plain text (stripped of `#*_` symbols and newlines).
- **Sorting**: By filename only (alphabetical). No date metadata support.
- **Routes**:
  - `GET /` — Dashboard grid with post cards + stats
  - `GET /post/<filename>` — Full post view with Markdown→HTML conversion
- **Security**: Path traversal blocked (`..` and `/` checks). Must end with `.md`.
- **CSS**: Hardcoded inline `<style>` blocks in each route template.

## Application Architecture (Bot)

- **Flow**: `build_prompt()` → `call_openrouter()` (DeepSeek-V4-Pro) → `markdown_to_html()` → `post_to_wordpress()`.
- **Prompt target**: SEO/GEO optimized articles about classic car restoration, in French, 800–1200 words.
- **API**: OpenRouter chat completions endpoint. Model: `deepseek/deepseek-v4-pro`.
- **WordPress**: REST API with Basic Auth (username + app password). Posts created as **private** status in a hidden category (`WP_HIDDEN_CAT_ID`).
- **Markdown→HTML**: Custom implementation in `bot.py` (very basic — only handles `#`, `##`, `###` headings and `<br>` line breaks). Does NOT use the `markdown` library.
- **Cron**: Configured to run every Monday at 09:00 by default.

## Config (`/.env`)

**Used by `app.py`**: `FLASK_ENV`, `FLASK_DEBUG`, `SECRET_KEY`, `HOST`, `PORT`

**Used by `bot.py`**: `OPENROUTER_API_KEY`, `WP_SITE`, `WP_USER`, `WP_APP_PASS`, `WP_HIDDEN_CAT_ID`

The `.env` file sits at the project root. `bot.py` loads it via `Path(__file__).with_name(".env")` — it looks for `.env` in the same directory as itself.

## Gotchas & Non-Obvious Patterns

1. **`view_post` runs `os.path.join` AFTER security checks** — the check at line 133 blocks `..` and `/` in the filename parameter before joining, so path traversal is prevented.
2. **`app.py` doesn't load `.env`** — Flask env vars are defined in `.env.example` but `app.py` never actually reads them (no `dotenv` import). They're effectively documentation-only.
3. **`bot.py`'s `markdown_to_html` is custom and limited** — only `#`, `##`, `###` headings, everything else is flat `<br>` separated lines. HTML entities are escaped first, so inline HTML in the AI's output won't render.
4. **Template variable `total_words` is only used on the dashboard** — the `view_post` route doesn't calculate or display word count.
5. **`deploy_blog.py` calls `os.geteuid()`** which does not exist on Windows — the script fails on that line if run locally on Windows.
6. **`deploy_bot.py` creates a `blog-bot/` subdirectory** on the VPS with its own copy of `bot.py` and `.env`. The root `.env` isn't used in production.
7. **All UI strings are in French** — dashboard labels, error messages, post excerpts. Bot prompt also targets French content.
8. **Posts sorted ONLY by filename** — there's no date, priority, or custom sort metadata. To control order, name files with prefixes like `01-first.md`, `02-second.md`.
9. **Multiple launch scripts that differ slightly** — `launch_blog_fixed.py` is the most robust (sets `debug=False`, adds `try/except` for imports, keeps terminal open on error). Prefer it over `launch_blog.py`.
10. **Blog post files in `posts/` vs `blog_post.md` at root** — `blog_post.md` is a tutorial/guide, NOT rendered by `app.py`. Only `posts/*.md` files are served.

## Testing Approach

`TEST_APP.py` performs a basic sanity check:
- Verifies `app.py` exists
- Creates `posts/` dir if missing
- Counts `.md` files
- Imports `app` and `get_posts` from `app.py`
- Calls `get_posts()` and prints each post title

No unit test framework (pytest/unittest) is configured. No test suite exists for `bot.py`.

## Deployment

- **Blog**: `deploy_blog.py` creates a venv, installs deps, generates systemd service + Nginx config (requires root). Production uses **Gunicorn** (`gunicorn app:app`), not Flask's dev server.
- **Bot**: `deploy_bot.py` copies files to `blog-bot/` subdirectory, installs `requests` + `python-dotenv`, creates `.env` from example, optionally sets up weekly cron.