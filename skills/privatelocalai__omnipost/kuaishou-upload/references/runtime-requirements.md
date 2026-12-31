# Runtime Requirements

This skill operates the `kuaishou` CLI of OmniPost. The project is named OmniPost; the Python package is still `social-auto-upload`, and the CLI command is `sau`.

## Running From Source

In the OmniPost source root, copy `conf.example.py` to `conf.py` following the README (keeping any existing configuration), then run:

```bash
uv sync --locked --python 3.12
uv run --no-sync sau kuaishou --help
```

Python 3.10–3.12 is supported, with 3.12 recommended. The Web console additionally requires `--extra web` plus a frontend install; see the source README for the full steps. Copying this skill alone does not install the project or its runtime dependencies.

The command contract in this skill uses the shorthand `sau ...`. It can be invoked directly in an environment with an activated `.venv` or where `sau` is on PATH; from the source root without an activated environment, use `uv run --no-sync sau ...`. Before invoking from outside the repository, first change into the correct source directory or locate the installed executable.

## Browser

The main upload flows use the stable system Google Chrome release. Installing only patchright Chromium is not a substitute for the system Chrome used with `channel="chrome"`. Some account validation steps in the Web console and older examples additionally use Playwright Chromium; set that up per the source README.

The CLI runs headless by default; `--headed` opens a visible window and `--headless` explicitly selects headless mode. If the login produces a QR-code image, that image can be shown to the user for scanning.
