# Tests for changelog_jsonl.py (convert / check / render / inline / append), for its now-format
# behavior, for archive-changelog.ps1's refusal in JSONL mode, and for convert_check.py.
# Needs Python 3.8+ as `python`, `python3` or `py` on PATH.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File changelog_jsonl_tests.ps1
# Fixtures are written under %TEMP%\cljsonl_tests_<id> and left there for inspection. Non-ASCII
# fixture text is built with [char] (powershell.exe 5.1 reads a BOM-less script as ANSI).
$ErrorActionPreference = 'Stop'
$tool = Join-Path $PSScriptRoot 'changelog_jsonl.py'
$checker = Join-Path $PSScriptRoot 'convert_check.py'
$archiver = Join-Path $PSScriptRoot 'archive-changelog.ps1'
$py = $null
foreach ($c in 'python', 'python3', 'py') {
    $cmd = Get-Command $c -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { $py = $cmd.Source; break }
}
if (-not $py) { Write-Output 'ERROR: no Python on PATH; nothing was tested'; exit 1 }
$root = Join-Path $env:TEMP ('cljsonl_tests_' + [guid]::NewGuid().ToString('N').Substring(0, 8))
[void](New-Item -ItemType Directory -Path $root -Force)
$utf8 = New-Object System.Text.UTF8Encoding($false)
$dash = [string][char]0x2014

$pass = 0; $fail = 0
function Check([string]$name, [bool]$ok, [string]$detail = '') {
    if ($ok) { $script:pass++; Write-Output "PASS  $name" } else { $script:fail++; Write-Output "FAIL  $name  $detail" }
}
function Invoke-Child([string]$exe, [string]$arguments, [string]$stdin = '') {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $exe
    $psi.Arguments = $arguments
    $psi.RedirectStandardOutput = $true; $psi.RedirectStandardError = $true; $psi.RedirectStandardInput = $true
    $psi.UseShellExecute = $false
    $psi.StandardOutputEncoding = $script:utf8
    $p = [System.Diagnostics.Process]::Start($psi)
    if ($stdin -ne '') { $b = $script:utf8.GetBytes($stdin); $p.StandardInput.BaseStream.Write($b, 0, $b.Length); $p.StandardInput.BaseStream.Flush() }
    $p.StandardInput.Close()
    $out = $p.StandardOutput.ReadToEnd(); $err = $p.StandardError.ReadToEnd(); $p.WaitForExit()
    return @{ code = $p.ExitCode; out = $out; err = $err }
}
function Run([string[]]$argList, [string]$stdin = '', [string]$script = $tool) {
    return Invoke-Child $script:py ((@($script) + $argList | ForEach-Object { "`"$_`"" }) -join ' ') $stdin
}
function W([string]$path, [string]$text) { [System.IO.File]::WriteAllText($path, $text, $script:utf8) }
function ReadU([string]$path) { return [System.IO.File]::ReadAllText($path, $script:utf8) }
function NewDir([string]$name) { $d = Join-Path $script:root $name; [void](New-Item -ItemType Directory -Path (Join-Path $d 'archive') -Force); return $d }

# Fixture: irregular separators (0, 1 and 2 blank lines), a non-date-led heading, a trailing
# space, an em dash, an author tag, a preamble with a blank line, archive ending without a blank.
$arcText = "# fixture -- harness changelog archive`nRead-only. Newest at top.`n`n> **Note:** paths may predate a move.`n" +
    "### 2026-09-03 -- third archived $dash dash`n- body three (model -- 2026-09-03)`n`n`n" +
    "### 2026-09-02 (later) -- second archived`n- body two with trailing space `n" +
    "### v1 $dash 2026-09-01 21:01 UTC`n- first ever`n"
$oldPointer = 'Older entries: see [archive/harness_changelog.md](archive/harness_changelog.md).'
$newPointer = "Older entries: changelog.jsonl (append-only, oldest first; search with grep, render with the checkpoint skill's changelog_jsonl.py render)."
$cpText = "# fixture`nLast updated: 2026-10-01 00:00 UTC (v3)`n`n## Status`nfixture`n`n## Files that matter`n- none`n`n## Harness changelog`n" +
    "### 2026-10-01 -- newest inline`n- newest body (owner ask; model implementation -- 2026-10-01)`n`n" +
    "### 2026-09-20 -- older inline`n- older body`n`n" + "$oldPointer`n`n## Next step`nPick.`n"

# --- convert + check ----------------------------------------------------------------
$d = NewDir 'conv'
$cp = Join-Path $d 'CHECKPOINT.md'; $arc = Join-Path $d 'archive\harness_changelog.md'; $jl = Join-Path $d 'changelog.jsonl'
W $cp $cpText; W $arc $arcText
$r = Run @('convert', '--checkpoint', $cp, '--archive', $arc, '--out', $jl)
Check 'V1 convert succeeds with both round-trips byte-identical' ($r.code -eq 0 -and ([regex]::Matches($r.out, 'BYTE-IDENTICAL')).Count -eq 2) "code=$($r.code) out=$($r.out) err=$($r.err)"
$jlLines = @([System.IO.File]::ReadAllLines($jl, $utf8))
Check 'V2 line count = preamble + 3 archive + 2 CHECKPOINT entries' ($jlLines.Count -eq 6) "lines=$($jlLines.Count)"
$recs = @($jlLines | ForEach-Object { $_ | ConvertFrom-Json })
Check 'V3 oldest first' ($recs[0].kind -eq 'preamble' -and $recs[1].heading -like '### v1*' -and $recs[5].heading -eq '### 2026-10-01 -- newest inline') "first=$($recs[1].heading) last=$($recs[5].heading)"
Check 'V4 derived fields: date, title, author, origin' ($recs[5].date -eq '2026-10-01' -and $recs[5].title -eq 'newest inline' -and $recs[5].author -eq 'owner ask; model implementation -- 2026-10-01' -and $recs[5].origin -eq 'checkpoint' -and $recs[1].date -eq '2026-09-01') "rec=$($jlLines[5])"
Check 'V5 em dash stored as UTF-8 text, not an escape (greppable)' ((ReadU $jl).Contains($dash)) ''
$r = Run @('convert', '--checkpoint', $cp, '--archive', $arc, '--out', $jl)
Check 'V6 convert refuses to overwrite an existing changelog.jsonl' ($r.code -eq 1 -and $r.out -match 'already exists') "code=$($r.code) out=$($r.out)"
W (Join-Path $d 'arc_tampered.md') ($arcText -replace 'body two', 'body 2')
$r = Run @('check', '--jsonl', $jl, '--archive', (Join-Path $d 'arc_tampered.md'))
Check 'V7 check catches a changed archive' ($r.code -eq 1 -and $r.out -match 'MISMATCH') "code=$($r.code) out=$($r.out)"
$d5 = NewDir 'noarc'; $jl5 = Join-Path $d5 'changelog.jsonl'
W (Join-Path $d5 'CHECKPOINT.md') $cpText
$r = Run @('convert', '--checkpoint', (Join-Path $d5 'CHECKPOINT.md'), '--out', $jl5)
$n5 = if (Test-Path -LiteralPath $jl5) { @([System.IO.File]::ReadAllLines($jl5, $utf8)).Count } else { -1 }
Check 'V8 convert without --archive writes only the CHECKPOINT entries and round-trips' ($r.code -eq 0 -and $n5 -eq 2 -and $r.out -match 'BYTE-IDENTICAL') "code=$($r.code) lines=$n5 out=$($r.out) err=$($r.err)"

# --- render -------------------------------------------------------------------------
$r = Run @('render', '--jsonl', $jl, '--archive-file')
Check 'R1 render --archive-file reproduces the archive byte for byte' ($r.out -ceq $arcText) "len got=$($r.out.Length) want=$($arcText.Length)"
$r = Run @('render', '--jsonl', $jl)
$iNew = $r.out.IndexOf('### 2026-10-01'); $iOld = $r.out.IndexOf('### v1')
Check 'R2 render is newest first' ($r.code -eq 0 -and $iNew -ge 0 -and $iOld -gt $iNew) "out=$($r.out)"
$r = Run @('render', '--jsonl', $jl, '--grep', 'trailing SPACE')
Check 'R3 render --grep is case-insensitive and returns only matches' ($r.out -match 'second archived' -and $r.out -notmatch 'newest inline') "out=$($r.out)"

# --- inline -------------------------------------------------------------------------
$r = Run @('inline', '--checkpoint', $cp, '--jsonl', $jl)
$want = $cpText.Replace("### 2026-09-20 -- older inline`n- older body`n`n", '').Replace($oldPointer, $newPointer)
Check 'I1 inline keeps exactly the newest entry + pointer, nothing else changes' ($r.code -eq 0 -and (ReadU $cp) -ceq $want) "got=[$(ReadU $cp)]"
$d2 = NewDir 'inl2'; $cp2 = Join-Path $d2 'CHECKPOINT.md'; $jl2 = Join-Path $d2 'changelog.jsonl'
W $cp2 ($cpText.Replace('- older body', '- older body EDITED')); W $jl2 (ReadU $jl)
$r = Run @('inline', '--checkpoint', $cp2, '--jsonl', $jl2)
Check 'I2 inline refuses to drop an entry that is not in the JSONL' ($r.code -eq 1 -and $r.out -match 'not in changelog.jsonl' -and (ReadU $cp2).Contains('EDITED')) "code=$($r.code) out=$($r.out)"

# --- append -------------------------------------------------------------------------
$entry = Join-Path $d 'entry.md'
W $entry "### 2026-10-02 -- next close`r`n- did a thing. (model -- 2026-10-02)`r`n`r`n`r`n"
$jlBefore = ReadU $jl; $cpBefore = ReadU $cp
$r = Run @('append', '--jsonl', $jl, '--entry-file', $entry, '--checkpoint', $cp)
$jlAfter = ReadU $jl; $cpAfter = ReadU $cp
Check 'A1 append adds exactly one line at the end' ($r.code -eq 0 -and $jlAfter.StartsWith($jlBefore) -and @($jlAfter.Substring($jlBefore.Length).TrimEnd("`n") -split "`n").Count -eq 1) "code=$($r.code) out=$($r.out)"
$lastRec = (@([System.IO.File]::ReadAllLines($jl, $utf8)))[-1] | ConvertFrom-Json
Check 'A2 appended record: CRLF normalized, one trailing blank line, origin checkpoint' ($lastRec.body -ceq "- did a thing. (model -- 2026-10-02)`n`n" -and $lastRec.origin -eq 'checkpoint' -and $lastRec.author -eq 'model -- 2026-10-02') "body=[$($lastRec.body)]"
$wantCp = $cpBefore.Replace("### 2026-10-01 -- newest inline`n- newest body (owner ask; model implementation -- 2026-10-01)`n`n", "### 2026-10-02 -- next close`n- did a thing. (model -- 2026-10-02)`n`n")
Check 'A3 append --checkpoint swaps the inline entry and changes nothing else' ($cpAfter -ceq $wantCp) "got=[$cpAfter]"
$r = Run @('append', '--jsonl', $jl, '--entry-file', $entry, '--checkpoint', $cp)
Check 'A4 a repeat of the last heading is refused, nothing written' ($r.code -eq 1 -and $r.out -match 'already has this heading' -and (ReadU $jl) -ceq $jlAfter -and (ReadU $cp) -ceq $cpAfter) "code=$($r.code) out=$($r.out)"
W $entry "### 2026-10-03 -- third close`n- from a file`n"
$lock = "$jl.lock"; W $lock 'held by test'
$r = Run @('append', '--jsonl', $jl, '--entry-file', $entry, '--lock-timeout', '1')
Check 'A5 a held lock blocks the append, nothing written' ($r.code -eq 1 -and $r.out -match 'holds the lock' -and (ReadU $jl) -ceq $jlAfter) "code=$($r.code) out=$($r.out)"
(Get-Item -LiteralPath $lock).LastWriteTime = (Get-Date).AddHours(-1)
$r = Run @('append', '--jsonl', $jl, '--entry-file', '-', '--lock-timeout', '1') "### 2026-10-03 -- third close`n- from stdin`n"
Check 'A6 a stale lock is taken over; entry read from stdin; lock removed after' ($r.code -eq 0 -and $r.out -match 'stale lock' -and -not (Test-Path -LiteralPath $lock)) "code=$($r.code) out=$($r.out) err=$($r.err)"
$r = Run @('append', '--jsonl', $jl, '--entry-file', '-') "- no heading here`n"
Check 'A7 an entry without a ### heading is refused' ($r.code -eq 1 -and $r.out -match 'must start with') "out=$($r.out)"
$r = Run @('append', '--jsonl', $jl, '--entry-file', '-') "### 2026-10-04 -- bad`n- line`n## Next step`n"
Check 'A8 an entry body containing a ## line is refused' ($r.code -eq 1 -and $r.out -match 'would break the section') "out=$($r.out)"
$d3 = NewDir 'badjl'; W (Join-Path $d3 'changelog.jsonl') "{`"date`":`"2026-01-01`"}`n{not json`n"
$r = Run @('append', '--jsonl', (Join-Path $d3 'changelog.jsonl'), '--entry-file', '-') "### 2026-10-04 -- x`n- y`n"
Check 'A9 append refuses when the existing file has an invalid line' ($r.code -eq 1 -and $r.out -match '(not valid JSON|lacks field)') "out=$($r.out)"
$d4 = NewDir 'crlf'; $crlfJl = Join-Path $d4 'changelog.jsonl'
W $crlfJl ((ReadU $jl).Replace("`n", "`r`n"))
$r = Run @('append', '--jsonl', $crlfJl, '--entry-file', '-') "### 2026-10-05 -- crlf close`n- after a CRLF checkout`n"
$crlfAfter = ReadU $crlfJl
Check 'A10 a CRLF checkout still appends, keeping CRLF throughout' ($r.code -eq 0 -and $crlfAfter.EndsWith("`r`n") -and ($crlfAfter.Replace("`r`n", '')).IndexOf("`n") -lt 0) "code=$($r.code) out=$($r.out)"

# --- archive-changelog.ps1 refuses in JSONL mode ------------------------------------
$beforeArc = ReadU $arc; $beforeCp = ReadU $cp
$r = Invoke-Child 'powershell.exe' "-NoProfile -ExecutionPolicy Bypass -File `"$archiver`" -Checkpoint `"$cp`" -Archive `"$arc`" -FromLine 11 -ToLine 13 -AtTop"
Check 'X1 archive-changelog.ps1 refuses in JSONL mode and moves nothing' ($r.code -eq 1 -and $r.out -match 'JSONL mode' -and (ReadU $cp) -ceq $beforeCp -and (ReadU $arc) -ceq $beforeArc) "code=$($r.code) out=$($r.out)"

# --- now-format: the CHECKPOINT keeps the newest heading line only ------------------
$d6 = NewDir 'nowfmt'; $cp6 = Join-Path $d6 'CHECKPOINT.md'; $jl6 = Join-Path $d6 'changelog.jsonl'
$head6 = "Last updated: 2026-10-01 00:00 UTC (v3)`n<!-- checkpoint-format: now -->`n## Status`nfixture`n`n## Harness changelog`n### 2026-10-01 -- newest inline`n"
W $cp6 ($head6 + "- newest body`n`n$oldPointer`n`n## Next step`nPick.`n")
$r = Run @('convert', '--checkpoint', $cp6, '--out', $jl6)
$r = Run @('inline', '--checkpoint', $cp6, '--jsonl', $jl6)
$want6 = $head6 + "$newPointer`n`n## Next step`nPick.`n"
Check 'S1 inline leaves the newest heading line + pointer, no body' ($r.code -eq 0 -and (ReadU $cp6) -ceq $want6) "code=$($r.code) got=[$(ReadU $cp6)]"
$r = Run @('append', '--jsonl', $jl6, '--entry-file', '-', '--checkpoint', $cp6) "### 2026-10-02 -- next close`n- did a thing.`n"
$want6b = $want6.Replace('### 2026-10-01 -- newest inline', '### 2026-10-02 -- next close')
$last6 = (@([System.IO.File]::ReadAllLines($jl6, $utf8)))[-1] | ConvertFrom-Json
Check 'S2 append swaps the heading line only; the body goes to changelog.jsonl' ($r.code -eq 0 -and (ReadU $cp6) -ceq $want6b -and $last6.body -ceq "- did a thing.`n`n") "code=$($r.code) got=[$(ReadU $cp6)]"
W $cp6 ($want6b.Replace('### 2026-10-02 -- next close', '### 2026-10-02 -- a heading in no record'))
$jl6Before = ReadU $jl6
$r = Run @('append', '--jsonl', $jl6, '--entry-file', '-', '--checkpoint', $cp6) "### 2026-10-03 -- third close`n- more.`n"
Check 'S3 an inline heading that is in no record is refused, nothing written' ($r.code -eq 1 -and $r.out -match 'not in changelog.jsonl' -and (ReadU $jl6) -ceq $jl6Before) "code=$($r.code) out=$($r.out)"

# --- convert_check.py ---------------------------------------------------------------
$r = Run @('--self-test') '' $checker
Check 'K1 convert_check.py self-test passes' ($r.code -eq 0 -and $r.out -match 'SELF-TEST PASS') "code=$($r.code) out=$($r.out) err=$($r.err)"
$r = Run @('--old', (Join-Path $d 'missing.md'), '--project', $d) '' $checker
Check 'K2 a missing pre-conversion copy is a usage error' ($r.code -eq 2) "code=$($r.code) out=$($r.out)"

Write-Output "---- $pass passed, $fail failed ----"
if ($fail -gt 0) { exit 1 } else { exit 0 }
