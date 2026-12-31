# Xiaohongshu CLI Contract

This skill assumes by default that the `sau` command is installed and callable in the current environment.

## Command List

### Login

```bash
sau xiaohongshu login --account <account>
```

- Required parameters:
  - `--account`
- What it does:
  - Starts the Xiaohongshu sign-in flow and generates or refreshes the cookie file for the given account
  - If a local QR-code image is produced during sign-in, the agent should show or send that image directly to the user for scanning instead of only returning its path
- About accounts:
  - `--account` takes a user-defined `account_name`; it does not have to be named `creator`
  - Each `account_name` maps to one account file, which allows separating accounts and running concurrent tasks

### Verify a Cookie

```bash
sau xiaohongshu check --account <account>
```

- Required parameters:
  - `--account`
- Expected output:
  - `valid`: the cookie is usable
  - `invalid`: the cookie is missing or no longer valid

### Upload a Video

```bash
sau xiaohongshu upload-video \
  --account <account> \
  --file <video-path> \
  [--title "<title>"] \
  [--desc "<description>"] \
  [--tags tag1,tag2] \
  [--schedule "YYYY-MM-DD HH:MM"] \
  [--thumbnail <image-path>] \
  [--debug] \
  [--headless | --headed]
```

- Required parameters:
  - `--account`
  - `--file`
- Optional parameters:
  - `--title`
  - `--desc`
  - `--tags`
  - `--schedule`
  - `--thumbnail`
  - `--debug`
  - `--headless`
  - `--headed`

### Upload a Note

```bash
sau xiaohongshu upload-note \
  --account <account> \
  --images <image-1> [image-2 ...] \
  [--title "<title>"] \
  [--note "<content>"] \
  [--tags tag1,tag2] \
  [--schedule "YYYY-MM-DD HH:MM"] \
  [--debug] \
  [--headless | --headed]
```

- Required parameters:
  - `--account`
  - `--images`
- Optional parameters:
  - `--title`
  - `--note`
  - `--tags`
  - `--schedule`
  - `--debug`
  - `--headless`
  - `--headed`

## Publishing Strategy

- If `--schedule` is not given, the CLI publishes immediately
- If `--schedule` is given, the CLI automatically switches to scheduled publishing
- The time format is:

```text
YYYY-MM-DD HH:MM
```

## Additional Notes

- `upload-video` supports only one video file per command
- `upload-note` supports multiple images per command
- For video descriptions, always use `--desc`
- For note bodies, always use `--note`
