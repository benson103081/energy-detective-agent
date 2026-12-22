$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $s.SelectVoice('Microsoft Hanhan Desktop')
    $s.Rate=-1
    $i=0
    $null=New-Item -ItemType Directory -Force -Path "$PSScriptRoot\.media"
    foreach ($line in (Get-Content "$PSScriptRoot\talk.txt" -Encoding UTF8)) {
        foreach ($part in ($line.Split('|')[-1].Split([char]0xFF0F))) {
            $s.SetOutputToWaveFile("$PSScriptRoot\.media\a$i.wav")
            $s.Speak($part)
            $s.SetOutputToNull()
            $i++
        }
    }
    Write-Output "$i audio clips"
} finally { $s.Dispose() }
