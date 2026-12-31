# Runtime Requirements

This Skill drives OmniPost's `bilibili` CLI. The project is called OmniPost; the Python package name remains `social-auto-upload`, and the CLI command is `sau`.

## Source Environment

In the OmniPost source root, follow the README and copy `conf.example.py` to `conf.py` (keep any existing settings), then run:

```bash
uv sync --locked --python 3.12
uv run --no-sync sau bilibili --help
```

Python 3.10–3.12 is supported; 3.12 is recommended. The web console additionally needs `--extra web` and a frontend install; see the source README for the full steps. Copying the Skill on its own does not install the project or its runtime dependencies.

The command contract in this Skill uses the shorthand `sau ...`. You can call it directly in an environment with an activated `.venv` or with `sau` on PATH; from the source root without an activated environment, use `uv run --no-sync sau ...`. Before calling from outside the repository, first change into the correct source directory or locate the installed executable.

## Bilibili Runtime

Bilibili runs through biliup; users do not need to install it manually. The relevant commands prepare a local runtime and check the upstream version, so access to the corresponding GitHub release is required; the CLI help check does not download the runtime.

Sign-in is best run by the user in a real local terminal. If the QR code displays incompletely in the terminal, open `qrcode.png` at the path shown in the command output. Later runs reuse the local runtime, but it may still check and update the upstream version.
