# Xiaohongshu Troubleshooting

## The `sau` command cannot be found

Try one of the following:

```powershell
.\.venv\Scripts\Activate.ps1
sau xiaohongshu --help
```

```powershell
.\.venv\Scripts\sau.exe xiaohongshu --help
```

```bash
uv run --no-sync sau xiaohongshu --help
```

If the project is not installed in the current environment, first create or keep `conf.py` per the source README, then run this from the source root:

```bash
uv sync --locked --python 3.12
```

## Cookie invalid or expired

First check the cookie status:

```bash
sau xiaohongshu check --account <account>
```

If it is invalid, sign in again:

```bash
sau xiaohongshu login --account <account>
```

## Headless sign-in and the QR code

If the user cannot use the terminal's QR-code output:

- Locate the temporary QR-code image printed by the CLI
- The agent should not just return the image path to the user
- The agent should prefer showing or sending the local QR-code image directly so the user can scan it

If the terminal QR code displays poorly, prefer the saved image path instead of repeatedly trying random terminal settings.

## Missing upload parameters

### Video upload

At minimum:

- `--account`
- `--file`

### Note upload

At minimum:

- `--account`
- `--images`

`--title` is optional for both videos and notes, but providing it explicitly is recommended. `--note` is an optional note body.

## Scheduled publishing

Use this time format:

```text
YYYY-MM-DD HH:MM
```

If scheduled publishing is not needed, drop `--schedule` to publish immediately instead.
