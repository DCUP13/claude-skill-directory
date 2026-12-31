# Runtime Requirements

This Skill drives OmniPost's `xiaohongshu` CLI. The project is called OmniPost; the Python package name remains `social-auto-upload`, and the CLI command is `sau`.

## Source Environment

In the OmniPost source root, follow the README and copy `conf.example.py` to `conf.py` (keep any existing settings), then run:

```bash
uv sync --locked --python 3.12
uv run --no-sync sau xiaohongshu --help
```

Python 3.10–3.12 is supported; 3.12 is recommended. The web console additionally needs `--extra web` and a frontend install; see the source README for the full steps. Copying the Skill on its own does not install the project or its runtime dependencies.

The command contract in this Skill uses the shorthand `sau ...`. You can call it directly in an environment with an activated `.venv` or with `sau` on PATH; from the source root without an activated environment, use `uv run --no-sync sau ...`. Before calling from outside the repository, first change into the correct source directory or locate the installed executable.

## Browser

The main upload flows use the stable system Google Chrome. A patchright Chromium install alone is not a substitute for the system Chrome used via `channel="chrome"`. Some web console account checks and the older examples additionally use Playwright Chromium; set that up per the source README.

The CLI runs headless by default; `--headed` opens a visible window, and `--headless` explicitly requests headless mode. If sign-in produces a QR-code image, show that image to the user for scanning.
