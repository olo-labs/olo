# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
[CmdletBinding()]
param([Parameter(Mandatory = $true)][string]$ManifestPath)
$ErrorActionPreference = 'Stop'
try {
    Add-Type -AssemblyName System.Speech
    $manifest = Get-Content -LiteralPath $ManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
    try {
        if ($speaker.GetInstalledVoices().Count -eq 0) {
            throw 'No Windows speech voices are available. Run create.bat in a normal Windows desktop session with an installed speech voice.'
        }
        $speaker.Rate = $manifest.rate
        if ($manifest.voice) { $speaker.SelectVoice($manifest.voice) }
        $format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(
            22050,
            [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,
            [System.Speech.AudioFormat.AudioChannel]::Mono)
        foreach ($slide in $manifest.slides) {
            $speaker.SetOutputToWaveFile($slide.path, $format)
            $speaker.Speak($slide.text)
            $speaker.SetOutputToNull()
        }
    }
    finally { $speaker.Dispose() }
}
catch {
    [Console]::Error.WriteLine("Narration failed: $($_.Exception.Message)")
    exit 1
}
