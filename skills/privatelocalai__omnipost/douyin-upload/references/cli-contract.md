# Douyin CLI Contract

This skill assumes that the `sau` command is already installed and callable in the current environment.

## Command List

### Login

```bash
sau douyin login --account <account>
```

- Required arguments:
  - `--account`
- Purpose:
  - Starts the Douyin login flow, generating or refreshing the cookie file for the specified account
  - If the login process generates a local QR-code image, the agent should prefer displaying/sending the image directly to the user for them to scan, instead of only returning its path
- Account notes:
  - `--account` accepts a user-defined `account_name`; it is not fixed to the name `creator`
  - Each `account_name` maps to a single account file, which supports isolating accounts and running concurrent tasks

### Verify Cookie

```bash
sau douyin check --account <account>
```

- Required arguments:
  - `--account`
- Expected output:
  - `valid`: the cookie is usable
  - `invalid`: the cookie is missing or has expired

### Upload Video

```bash
sau douyin upload-video \
  --account <account> \
  --file <video-path> \
  --title "<title>" \
  [--desc "<description>"] \
  [--tags tag1,tag2] \
  [--schedule "YYYY-MM-DD HH:MM"] \
  [--thumbnail <image-path>] \
  [--product-link <url>] \
  [--product-title "<title>"] \
  [--debug] \
  [--headless | --headed]
```

- Required arguments:
  - `--account`
  - `--file`
  - `--title`
- Optional arguments:
  - `--desc`
  - `--tags`
  - `--schedule`
  - `--thumbnail`
  - `--product-link`
  - `--product-title`
  - `--debug`
  - `--headless`
  - `--headed`

### Upload Note

```bash
sau douyin upload-note \
  --account <account> \
  --images <image-1> [image-2 ...] \
  --title "<title>" \
  [--note "<content>"] \
  [--tags tag1,tag2] \
  [--schedule "YYYY-MM-DD HH:MM"] \
  [--debug] \
  [--headless | --headed]
```

- Required arguments:
  - `--account`
  - `--images`
  - `--title`
- Optional arguments:
  - `--note`
  - `--tags`
  - `--schedule`
  - `--debug`
  - `--headless`
  - `--headed`

## Publishing Strategy

- If `--schedule` is not passed, the CLI publishes immediately
- If `--schedule` is passed, the CLI automatically switches to scheduled publishing
- The time format is:

```text
YYYY-MM-DD HH:MM
```

## Additional Notes

- `upload-video` supports only one video file per command
- `upload-note` supports multiple images per command
- The video description field always uses `--desc`
- The note body always uses `--note`
- `upload-note` does not currently support GIF
- `upload-note` currently supports at most 35 images
