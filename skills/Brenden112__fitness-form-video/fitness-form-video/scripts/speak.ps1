param([string] $Destination)
$ErrorActionPreference = 'Stop'
[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
$Words = [Console]::In.ReadToEnd()
Add-Type -AssemblyName System.Speech
$Voice = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $Chinese = $Voice.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'zh-CN' } | Select-Object -First 1
    if (-not $Chinese) { throw 'No enabled zh-CN desktop voice' }
    $Voice.SelectVoice($Chinese.VoiceInfo.Name)
    $Voice.SetOutputToWaveFile($Destination)
    $Voice.Speak($Words)
} finally {
    $Voice.Dispose()
}
