# login
# Recommended: run this yourself in a real local terminal.
# If the QR code displays incompletely in the terminal, open qrcode.png in the current directory and scan it directly.
$account = "account_a"
# account_name is user-defined. One account_name maps to one account file.
# You can prepare multiple account names and run them in parallel.

sau bilibili login --account $account

# check
sau bilibili check --account $account

# upload video
sau bilibili upload-video `
  --account $account `
  --file .\videos\demo.mp4 `
  --title "Bilibili CLI Demo" `
  --desc "Bilibili CLI Demo" `
  --tid 249 `
  --tags 足球,测试 `
  --schedule "2026-03-26 16:00"
