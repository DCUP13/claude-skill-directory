# Bilibili Troubleshooting

## 1. The first run is slow

This is expected.

The reason is usually that the program is downloading `biliup` automatically.

## 2. The automatic download fails

Check the following first:

- Whether the current network can reach GitHub
- Whether the GitHub release is reachable
- Whether the local directory is writable
- On slow connections from within China, use `https://gh-proxy.com/` or `https://gh-proxy.org/` to reach the corresponding release URL when troubleshooting
- Example:
  - `https://gh-proxy.org/https://github.com/biliup/biliup/releases/download/v1.1.29/biliupR-v1.1.29-aarch64-linux.tar.xz`

## 3. `check` returns `invalid`

Common causes:

- The account file does not exist
- The login information has expired
- `biliup renew` failed

Recommended actions:

```bash
sau bilibili login --account <account>
```

## 4. A `not a terminal` error during sign-in

Common causes:

- You triggered `sau bilibili login` in a non-interactive environment
- For example an agent's command executor, a piped environment, or a process whose standard output has been taken over

Recommended actions:

- Run it in a real local terminal yourself instead:

```bash
sau bilibili login --account <account>
```

- If the QR code displays incompletely in the terminal, open `qrcode.png` in the current directory and scan it directly

## 5. The upload fails

Check these first:

- Whether `--tid` is correct
- Whether the video file actually exists
- Whether the title, description, and tags meet the platform's requirements
- Whether the current login information is still valid

## 6. Behavior changes after an upstream update

The current Bilibili integration automatically follows the latest upstream `biliup` release.

If upstream command behavior changes, it may affect this project's Bilibili CLI.

When troubleshooting, also confirm:

- The version of `biliup` that was downloaded
- Whether the upstream release changed recently
