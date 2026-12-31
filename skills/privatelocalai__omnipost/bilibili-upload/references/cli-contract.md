# Bilibili CLI Contract

This skill assumes that the `sau` command is already installed and callable in the current environment.

## Command List

### Login

```bash
sau bilibili login --account <account>
```

- Required parameters:
  - `--account`
- What it does:
  - Prepares `biliup` automatically
  - Triggers the Bilibili sign-in flow
- About accounts:
  - `--account` takes a user-defined `account_name`; it does not have to be named `creator`
  - Each `account_name` maps to one account file, which allows separating accounts and running concurrent tasks
- About signing in:
  - This command should be run by the user in a real local terminal
  - If the QR code displays incompletely in the terminal, open `qrcode.png` in the current directory and scan it directly
  - Agents should not force this command in a non-interactive environment

### Verify an Account

```bash
sau bilibili check --account <account>
```

- Required parameters:
  - `--account`
- Expected output:
  - `valid`
  - `invalid`

### Upload a Video

```bash
sau bilibili upload-video \
  --account <account> \
  --file <video-path> \
  --title "<title>" \
  --desc "<desc>" \
  --tid <category-id> \
  [--tags tag1,tag2] \
  [--schedule "YYYY-MM-DD HH:MM"]
```

- Required parameters:
  - `--account`
  - `--file`
  - `--title`
  - `--desc`
  - `--tid`
- Optional parameters:
  - `--tags`
  - `--schedule`

## Additional Notes

- `--tid` is required
- `--tags` is a comma-separated list
- `--schedule` uses the unified `sau` time format
- The program prepares and updates `biliup` automatically
