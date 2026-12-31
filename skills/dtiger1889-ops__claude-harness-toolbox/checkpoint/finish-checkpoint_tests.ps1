# Tests for finish-checkpoint.ps1: a relative path on an over-cap close, the thread sort, JSONL mode,
# the long-thread warning, and the now-format limits. Each case runs the finisher in a fresh
# powershell.exe whose working directory is the fixture folder.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File finish-checkpoint_tests.ps1
# Fixtures are written under %TEMP%\fcp_tests_<id> and left there for inspection.
$ErrorActionPreference = 'Stop'
$finisher = Join-Path $PSScriptRoot 'finish-checkpoint.ps1'
$root = Join-Path $env:TEMP ('fcp_tests_' + [guid]::NewGuid().ToString('N').Substring(0, 8))
[void](New-Item -ItemType Directory -Path $root -Force)
$enc = New-Object System.Text.UTF8Encoding($false)
Remove-Item Env:HARNESS_OWNER_TAG -ErrorAction SilentlyContinue
$n = 0; $pass = 0; $fail = 0
function Check([string]$name, [bool]$ok, [string]$detail = '') {
    if ($ok) { $script:pass++; Write-Output "PASS  $name" } else { $script:fail++; Write-Output "FAIL  $name  $detail" }
}
function New-Fixture([string[]]$content) {
    $script:n++
    $dir = Join-Path $script:root "proj$script:n"
    [void](New-Item -ItemType Directory -Path $dir -Force)
    [System.IO.File]::WriteAllText((Join-Path $dir 'CHECKPOINT.md'), ([string]::Join("`n", $content) + "`n"), $script:enc)
    return $dir
}
function Invoke-Finisher([string]$dir) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = 'powershell.exe'
    $psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$script:finisher`" -Checkpoint CHECKPOINT.md"
    $psi.WorkingDirectory = $dir
    $psi.RedirectStandardOutput = $true; $psi.RedirectStandardError = $true; $psi.UseShellExecute = $false
    $p = [System.Diagnostics.Process]::Start($psi)
    $out = $p.StandardOutput.ReadToEnd(); $err = $p.StandardError.ReadToEnd(); $p.WaitForExit()
    return @{ code = $p.ExitCode; out = $out; err = $err; lines = [System.IO.File]::ReadAllLines((Join-Path $dir 'CHECKPOINT.md')); bytes = (Get-Item -LiteralPath (Join-Path $dir 'CHECKPOINT.md')).Length }
}
function Same-ButStamp([string[]]$a, [string[]]$b) {
    if ($a.Count -ne $b.Count) { return $false }
    for ($i = 1; $i -lt $a.Count; $i++) { if ($a[$i] -cne $b[$i]) { return $false } }
    return $true
}
$top = @('Last updated: 2026-01-01 00:00 UTC (v1)', '', '## Status', 'fixture', '', '## Goal', 'fixture', '')

# --- A. relative path + over cap: archives beside the file, back under the cap --------
$c = $top + @('## Files that matter')
for ($i = 1; $i -le 80; $i++) { $c += "- filler file entry $i" }
$c += @('', '## Harness changelog')
for ($i = 15; $i -ge 1; $i--) { $c += @(("### 2026-01-{0:D2} -- entry $i" -f $i), "- body $i", '') }
$c += @('## Next step', 'fixture')
$dir = New-Fixture $c
$r = Invoke-Finisher $dir
$arc = Join-Path $dir 'archive\harness_changelog.md'
Check 'A1 over-cap close with a bare filename archives and exits 0' ($c.Count -gt 120 -and $r.code -eq 0 -and $r.lines.Count -le 120) "pre=$($c.Count) post=$($r.lines.Count) code=$($r.code) out=$($r.out) err=$($r.err)"
Check 'A2 the archive sits beside the CHECKPOINT and holds the oldest entry' ((Test-Path -LiteralPath $arc) -and [System.IO.File]::ReadAllText($arc).Contains('### 2026-01-01 -- entry 1')) "out=$($r.out)"
Check 'A3 the newest two entries stay inline' (@($r.lines | Where-Object { $_ -match '^### ' }).Count -eq 2 -and $r.lines -contains '### 2026-01-15 -- entry 15') "out=$($r.out)"

# --- B. Open threads come back in tag order -------------------------------------------
$dir = New-Fixture ($top + @('## Open threads', '- agent low item [agent] [low]', '- owner high item [owner] [high]', '- owner low item [owner] [low]', '- agent high item [agent] [high]', '', '## Next step', 'fixture'))
$r = Invoke-Finisher $dir
$order = (@($r.lines | Where-Object { $_ -match '^- ' } | ForEach-Object { ($_ -split ' item')[0] }) -join ',')
Check 'B1 owner-low, owner-high, agent-low, agent-high' ($r.code -eq 0 -and $order -eq '- owner low,- owner high,- agent low,- agent high') "order=$order out=$($r.out)"

# --- C. JSONL mode: over cap, but no entry is moved -----------------------------------
$c = $top + @('## Files that matter')
for ($i = 1; $i -le 130; $i++) { $c += "- filler file entry $i" }
$c += @('', '## Harness changelog')
for ($i = 5; $i -ge 1; $i--) { $c += @("### 2026-01-0$i -- entry $i", "- body $i", '') }
$c += @('## Next step', 'fixture')
$dir = New-Fixture $c
[System.IO.File]::WriteAllText((Join-Path $dir 'changelog.jsonl'), "{}`n", $enc)
$r = Invoke-Finisher $dir
Check 'C1 JSONL mode over cap exits 2 and skips the auto-archive' ($r.code -eq 2 -and $r.out -match 'JSONL mode' -and (Same-ButStamp $c $r.lines) -and -not (Test-Path -LiteralPath (Join-Path $dir 'archive'))) "code=$($r.code) out=$($r.out)"

# --- D. the 350-character warning counts only bullets that link a doc -----------------
$pad = ' padding' * 50
$dir = New-Fixture ($top + @('## Open threads',
    "- backticked doc: ``notes/import.md``$pad [agent] [low]",
    "- linked doc: [import](notes/import.md)$pad [agent] [low]",
    "- web page only: [docs](https://vendor.example/guide.md)$pad [agent] [low]",
    "- no doc, edits ``CLAUDE.md``$pad [agent] [low]", '', '## Next step', 'fixture'))
$r = Invoke-Finisher $dir
Check 'D1 exactly the two doc-linked long bullets warn' ($r.out -match 'WARN: 2 Open-threads bullet\(s\) exceed 350 chars') "out=$($r.out)"

# --- E. now-format: 8,000 bytes, one pointer line, 200-character threads, no archive --
function New-NowFixture([int]$bytes, [bool]$marker = $true, [string[]]$threads = @('- fixture thread [agent] [low]'), [string[]]$ftm = @('Index: FILES.md (read on demand).'), [string[]]$changelog = @()) {
    # A CHECKPOINT.md of exactly $bytes bytes (LF, ASCII), padded in a Key decisions section.
    $head = @('Last updated: 2026-01-01 00:00 UTC (v1)')
    if ($marker) { $head += '<!-- checkpoint-format: now -->' }
    $head += @('## Status', 'fixture', '## Key decisions')
    $tail = @('## Open threads') + $threads + @('## Files that matter') + $ftm
    if ($changelog.Count -gt 0) { $tail += @('## Harness changelog') + $changelog }
    $tail += @('## Next step', 'fixture')
    $rest = $bytes
    foreach ($l in ($head + $tail)) { $rest -= $l.Length + 1 }
    $padding = @()
    while ($rest -gt 0) {
        $take = [Math]::Min($rest, 191)
        if (($rest - $take) -eq 1) { $take -= 1 }
        $padding += ('p' * ($take - 1)); $rest -= $take
    }
    return New-Fixture ($head + $padding + $tail)
}
$r = Invoke-Finisher (New-NowFixture 8001)
Check 'E1 8,001 bytes exits 2 and names the 8000 cap' ($r.bytes -eq 8001 -and $r.code -eq 2 -and $r.out -match 'OVER CAP \(120 ln / 8000 bytes') "bytes=$($r.bytes) code=$($r.code) out=$($r.out)"
$r = Invoke-Finisher (New-NowFixture 8001 $false)
Check 'E2 the same 8,001 bytes without the marker exits 0' ($r.bytes -eq 8001 -and $r.code -eq 0) "bytes=$($r.bytes) code=$($r.code) out=$($r.out)"
$r = Invoke-Finisher (New-NowFixture 8000)
Check 'E3 exactly 8,000 bytes exits 0 and says hovering' ($r.bytes -eq 8000 -and $r.code -eq 0 -and $r.out -match 'HOVERING') "bytes=$($r.bytes) code=$($r.code) out=$($r.out)"
$two = @('Index: FILES.md (read on demand).', '- `./a.md` -- a second line')
$r = Invoke-Finisher (New-NowFixture 3000 $true @('- fixture thread [agent] [low]') $two)
Check 'E4 a second line under Files that matter exits 2' ($r.code -eq 2 -and $r.out -match 'FILES THAT MATTER') "code=$($r.code) out=$($r.out)"
$r = Invoke-Finisher (New-NowFixture 3000 $false @('- fixture thread [agent] [low]') $two)
Check 'E5 the same two lines without the marker exit 0' ($r.code -eq 0) "code=$($r.code) out=$($r.out)"
$dir = New-NowFixture 8200 $true @('- fixture thread [agent] [low]') @('Index: FILES.md (read on demand).') @('### 2026-01-03 -- entry 3', '### 2026-01-02 -- entry 2', '### 2026-01-01 -- entry 1')
$before = [System.IO.File]::ReadAllLines((Join-Path $dir 'CHECKPOINT.md'))
$r = Invoke-Finisher $dir
Check 'E6 over cap: nothing is auto-archived, every line but the stamp unchanged' ($r.code -eq 2 -and $r.out -match 'nothing is auto-archived' -and (Same-ButStamp $before $r.lines) -and -not (Test-Path -LiteralPath (Join-Path $dir 'archive'))) "code=$($r.code) out=$($r.out)"
$r = Invoke-Finisher (New-NowFixture 3000 $true @(('- ' + ('t' * 184) + ' [agent] [low]'), ('- ' + ('t' * 185) + ' [agent] [low]')))
Check 'E7 a 201-character thread warns, a 200-character one does not' ($r.code -eq 0 -and $r.out -match 'WARN: 1 Open-threads line\(s\) exceed 200 chars') "code=$($r.code) out=$($r.out)"

Write-Output "---- $pass passed, $fail failed ----"
if ($fail -gt 0) { exit 1 } else { exit 0 }
