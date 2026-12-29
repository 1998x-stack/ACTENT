# ACTENT

Turn intention into action.

Local evaluation build. Capture an intention, review actions and dependencies, choose a time budget, focus and reflect. The Chinese web interface uses plain scripts and the FastAPI service. No frontend build or AI account is needed.

## Run locally

From the repository root on macOS with uv and Python 3.12:

```sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r backend/requirements.lock
python -m uvicorn --app-dir backend main:app --host 127.0.0.1 --port 8000
```

Open [ACTENT](http://127.0.0.1:8000/) and register a local test account. Visit [/api/health](http://127.0.0.1:8000/api/health) or [/docs](http://127.0.0.1:8000/docs) for API details. Keep the same origin for browser preferences. Registration is open. Keep the service on loopback. Do not serve the repository with a general static file server.

The previous database path is still `data/ceqt.db`. For a disposable trial, run the following **before** starting the server.

```sh
trial=$(mktemp -d)
export DATABASE_PATH="$trial/trial.db" AUDIT_DIR="$trial/audit" LOG_DIR="$trial/logs"
```

The service uses a private key file beside the database when JWT_SECRET is unset. If using an existing configured key, provide the same environment variable, minimum 32 bytes. Do not publish keys, exports or database files. AI is optional. Set both DEEPSEEK_API_KEY and DEEPSEEK_DEFAULT_MODEL on a trusted local server only. A configured provider is shared by registered accounts and can incur costs. No real provider is used by tests. The browser stores a bearer token and local appearance/capacity preferences. Logout clears browser credentials. It does not revoke a copied token.

## Compatibility and recovery

Opening `index.html` directly provides a legacy workspace export tool. Use the original browser profile and file location. It reads the explicitly named tasks_* array with currentWorkspace or currentUser as a name hint. Import one JSON file at a time under 设置. Confirm the workspace and recipient account. Original browser keys remain untouched. Imported IDs map to new UUIDs by owner, workspace and original ID. Repeat imports skip known IDs. A server export is for inspection and portability, not a workspace import or a full backup.

For an existing database, make a consistent snapshot first. Run only with your own local database. Startup also takes a snapshot before upgrading a recognized older schema. Migrations are additive. Use a fresh destination for every command.

```sh
python backend/database/snapshot.py data/ceqt.db data/pre-actent.db
# Stop the server before switching files. Keep the upgraded database intact.
python backend/database/snapshot.py data/pre-actent.db data/restored.db
export DATABASE_PATH="$PWD/data/restored.db"
```

For rollback, use the pre-upgrade code with the restored database in a separate checkout. Avoid opening the old automatic browser importer with real data. Keep snapshots private. Switching key files requires login again.

## Verification

```sh
uv pip install -r tests/requirements.txt
python -m unittest discover -s tests -v
python tests/legacy_restore.py
python tests/run_browser.py
python tests/benchmark.py
(cd docs/ACTENT_V2 && python -m unittest discover -s tests -v)
```

The browser runner uses an installed Chrome on macOS, a temporary database and a loopback port. It refreshes screenshots in docs/evidence. The last command exercises only the supplied examples. See [status and remaining gates](docs/IMPLEMENTATION_STATUS.md) and [中文指南](USER_GUIDE.md).

## Keyboard Shortcuts

| Key | Action |
|---|---|
| `Esc` | Close modals/menus |
| `Ctrl + N` | New task at matrix center |
| `Ctrl + K` | Focus search bar |
| `Ctrl + F` | Focus filter chips |
| `1` | Matrix view |
| `2` | List view |
| `3` | Profile view |
| `?` | Help overlay |

## Constraints

- **No build step** for frontend. Use the same-origin server.
- **No framework** on frontend. Vanilla JS with `window.CEQT` namespace.
- **No ES modules**. Plain `<script>` tags, dependency order: `data.js` → `app.js`.
- **Tested backend** with CPython 3.12 on macOS.
- **Chart.js from CDN**. Version 4.4.0 is loaded on demand in app.js. Counts remain readable without the CDN.

## License

MIT
