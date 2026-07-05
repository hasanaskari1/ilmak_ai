# Ilmak AI – Mini MVP Technical Demo

A **minimal, end-to-end AI flow inside Frappe Framework**. It proves one thing:
a complete Frappe flow — UI → whitelisted API → AI service/provider layer →
DocType persistence → audit logging — can be implemented and run.

> This is intentionally small. It is **not** the full Ilmak AI platform. There
> is no student/teacher/course/quiz/LMS logic here — only the summary flow.

## What it does

Open a **Lesson**, click **Generate Summary**, and the app:

1. Calls a Frappe backend method (`ilmak_ai.api.generate_summary`).
2. Loads the Lesson and reads its content (HTML stripped).
3. Passes the content to an **AI service layer**, which selects a **provider**.
4. The provider (real **OpenAI** or **Mock**) returns a summary.
5. The summary is **saved on the Lesson** (`ai_summary`).
6. An **AI Log** record is written for the request (success or failure).
7. The Lesson UI reloads and **displays the summary** — no copy/paste needed.

Works fully **without any paid API key** thanks to the built-in Mock provider.

---

## Architecture (clean layer separation)

| Layer | File(s) |
| --- | --- |
| UI / frontend | `ilmak_ai/ilmak_ai/doctype/lesson/lesson.js` |
| Frappe API / backend method | `ilmak_ai/api.py` |
| AI service / orchestration | `ilmak_ai/ai/service.py` |
| AI provider layer | `ilmak_ai/ai/providers/{base,mock,openai_provider}.py` |
| DocType persistence | `Lesson`, `AI Log` DocTypes |
| Config (secrets kept out of code) | `Ilmak AI Settings` (single DocType) |

The UI never contains AI logic. The API method is thin and only validates +
delegates. Providers never import Frappe. The service is the only place that
ties configuration, provider calls, persistence and logging together.

### Project structure

```
ilmak_ai/                              # git repo root
├── README.md
├── license.txt
├── pyproject.toml
├── .gitignore
└── ilmak_ai/                          # python package / Frappe app
    ├── __init__.py                    # __version__
    ├── hooks.py                       # app metadata + after_install
    ├── modules.txt                    # "Ilmak AI"
    ├── patches.txt
    ├── install.py                     # seeds settings + sample Lesson
    ├── api.py                         # @frappe.whitelist generate_summary()
    ├── ai/
    │   ├── service.py                 # orchestration: provider + log + save
    │   └── providers/
    │       ├── base.py                # AIProvider abstract (no frappe import)
    │       ├── mock.py                # MockProvider (deterministic, offline)
    │       └── openai_provider.py     # OpenAIProvider (real API)
    ├── tests/
    │   ├── test_mock_provider.py      # standalone unit tests (no bench)
    │   └── test_lesson_flow.py        # in-site end-to-end test
    └── ilmak_ai/                       # module "Ilmak AI"
        └── doctype/
            ├── lesson/                 # Lesson DocType (+ lesson.js)
            ├── ai_log/                 # AI Log DocType
            └── ilmak_ai_settings/      # Ilmak AI Settings (single)
```

---

## Prerequisites

- A working **Frappe Bench** environment (Frappe **v15**).
- **Python 3.10–3.12**, **Node 18/20**, **MariaDB 10.6+**, **Redis**.
  (These are standard Frappe requirements — see the
  [Frappe installation docs](https://frappeframework.com/docs/user/en/installation).)
- An existing bench and a site, e.g. created with:

```bash
bench init --frappe-branch version-15 frappe-bench
cd frappe-bench
bench new-site demo.localhost
```

> This demo does **not** ship a bench. It is a Frappe **app** you install into
> an existing bench.

---

## Installation

From your **bench root** (`frappe-bench/`):

```bash
# 1. Get the app into the bench (choose one)
#    a) from GitHub (once pushed):
bench get-app https://github.com/<your-user>/ilmak_ai
#    b) or from a local clone:
bench get-app /path/to/ilmak_ai

# 2. Install the app onto your site
bench --site demo.localhost install-app ilmak_ai

# 3. Apply schema (creates the Lesson / AI Log / Settings tables)
bench --site demo.localhost migrate

# 4. Build assets (loads the Lesson form script)
bench build --app ilmak_ai

# 5. Start (if not already running)
bench start
```

On install, an `after_install` hook automatically seeds:
- default **Ilmak AI Settings** (Mock provider), and
- one **sample Lesson**: *"Introduction to Photosynthesis"*.

---

## Sample Lesson

A sample Lesson is created automatically at install time. To (re)create it
manually at any point:

```bash
bench --site demo.localhost execute ilmak_ai.install.after_install
```

This is idempotent — it will not create duplicates.

---

## Open the Lesson UI

1. Log in to Frappe Desk (`http://demo.localhost:8000`) as Administrator.
2. Go to the **Lesson** list: `http://demo.localhost:8000/app/lesson`.
3. Open **Introduction to Photosynthesis**.
4. You will see: **Lesson Title**, **Lesson Content**, an **AI Summary** area
   (read-only), and a **Generate Summary** button (top-right).

---

## Test Generate Summary

1. On the Lesson form, click **Generate Summary**.
2. The form shows a **loading state** ("Generating AI summary…").
3. On success: the page reloads, the **AI Summary** field is filled, and a
   green toast shows which provider was used.
4. On failure: a clear red error dialog is shown; an AI Log is still recorded.

In default (Mock) mode the summary begins with `[MOCK AI] Summary (...)`.

---

## Verify the AI Log

1. Go to the **AI Log** list: `http://demo.localhost:8000/app/ai-log`.
2. You will see a new record per Generate Summary click.
3. Open it to confirm the stored fields:
   - **Lesson** (link), **AI Operation** (`summarize`), **Provider / Mode**
     (`Mock`/`OpenAI`), **Status** (`Success`/`Failed`),
     **Request Timestamp**, **Source Content** (HTML-stripped input),
     **Generated Response**, and **Error Message** (on failure).

---

## AI modes

### Mock mode (default — no key required)

Nothing to configure. `Ilmak AI Settings → AI Provider = Mock`. Returns a
deterministic, predictable summary. Ideal for reviewers and CI.

### Real OpenAI mode

1. Go to **Ilmak AI Settings** (`/app/ilmak-ai-settings`).
2. Set **AI Provider = OpenAI**.
3. Provide the API key by **one** of these (secrets never live in source):
   - paste it into **OpenAI API Key** (stored encrypted), **or**
   - set an environment variable before starting bench:
     ```bash
     export OPENAI_API_KEY=sk-...
     ```
   - or add it to `sites/<site>/site_config.json`:
     ```json
     { "openai_api_key": "sk-..." }
     ```
4. (Optional) set **OpenAI Model** (default `gpt-4o-mini`) and **Base URL**
   (default `https://api.openai.com/v1`, any OpenAI-compatible gateway works).

**Safety fallback:** if OpenAI is selected but no key is found anywhere, the
service automatically falls back to Mock mode so the demo never hard-fails.

---

## Running the tests

Standalone provider tests (no bench, no key needed):

```bash
cd ilmak_ai          # the app root (folder that contains the inner ilmak_ai/)
python -m unittest ilmak_ai.tests.test_mock_provider -v
```

Full in-site end-to-end test (requires a bench + site):

```bash
bench --site demo.localhost run-tests --module ilmak_ai.tests.test_lesson_flow
```

---

## Verified live run

This app was installed and run end-to-end on a real Frappe v15 bench
(macOS, Apple Silicon). The exact working setup:

```bash
# System deps (Homebrew)
brew install mariadb redis python@3.12 uv
brew services start mariadb
brew services start redis
npm install -g yarn

# Point MariaDB at utf8mb4 (required by Frappe) then restart it
#   -> /opt/homebrew/etc/my.cnf.d/frappe.cnf :
#      [mysqld]
#      character-set-client-handshake = FALSE
#      character-set-server = utf8mb4
#      collation-server = utf8mb4_unicode_ci
#      [mysql]
#      default-character-set = utf8mb4
brew services restart mariadb

# bench CLI (Frappe v15 needs Python 3.10–3.12; 3.12 used here)
python3.12 -m venv ~/.bench-venv && ~/.bench-venv/bin/pip install frappe-bench
export PATH="$HOME/.bench-venv/bin:/opt/homebrew/opt/mariadb/bin:$PATH"

bench init --frappe-branch version-15 --python /opt/homebrew/bin/python3.12 frappe-bench
cd frappe-bench
bench new-site demo.localhost --db-root-password <root-pw> --admin-password admin123
bench get-app /path/to/ilmak_ai
bench --site demo.localhost install-app ilmak_ai
bench build
bench --site demo.localhost set-config allow_tests true   # only needed to run tests
bench serve --port 8000     # or: bench start
```

### Test results (actually executed)

| Check | Command | Result |
| --- | --- | --- |
| In-site end-to-end tests (2) | `bench --site demo.localhost run-tests --module ilmak_ai.tests.test_lesson_flow` | **PASS (2/2)** |
| Standalone Mock provider tests (6) | `python -m unittest ilmak_ai.tests.test_mock_provider` | **PASS (6/6)** |
| DocTypes created | live DB | `Lesson`, `AI Log`, `Ilmak AI Settings` |
| Sample Lesson seeded on install | live DB | *Introduction to Photosynthesis* |
| Live API call (console) | `ilmak_ai.api.generate_summary(...)` | Success; summary saved; AI Log created; HTML stripped |
| Live API call over HTTP | `POST /api/method/ilmak_ai.api.generate_summary` (token auth) | `{"message":{"status":"Success","provider":"Mock", ...}}` |

## License

MIT — see `license.txt`.
