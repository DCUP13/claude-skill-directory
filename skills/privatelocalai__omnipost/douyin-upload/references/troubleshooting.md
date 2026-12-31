# Troubleshooting

## `sau` Command Not Found

Try one of the following:

```powershell
.\.venv\Scripts\Activate.ps1
sau douyin --help
```

```powershell
.\.venv\Scripts\sau.exe douyin --help
```

```bash
uv run --no-sync sau douyin --help
```

If the project is not yet installed in the current environment, first create or keep `conf.py` as described in the source-code README, then run this from the source root:

```bash
uv sync --locked --python 3.12
```

## Cookie Invalid or Expired

First check the cookie status:

```bash
sau douyin check --account <account>
```

If it is invalid, log in again:

```bash
sau douyin login --account <account>
```

## Handling the Headless Login QR Code

If the user cannot use the terminal's QR-code output:

- Look for the temporary QR-code image printed by the CLI
- The agent should not just return the image path to the user
- The agent should prefer displaying/sending the local QR-code image directly to the user for them to scan

If the terminal QR code does not render properly, prefer using the saved image path instead of repeatedly trying random terminal settings.

## Missing Upload Arguments

### Video Upload

At a minimum:

- `--account`
- `--file`
- `--title`

### Note Upload

At a minimum:

- `--account`
- `--images`
- `--title`

`--note` is currently an optional note body.

## Image Limits

For `upload-note`:

- GIF is not supported
- At most 35 images

If these limits are exceeded, first reduce the number of images or replace the file format, then retry.

## Scheduled Publishing

The time format is:

```text
YYYY-MM-DD HH:MM
```

If scheduled publishing is not needed, remove `--schedule` and it will publish immediately.
