param([switch]$KeepSlides)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    $env:PYTHONUTF8='1'
    if (!$KeepSlides) {
        python scripts/record.py
        if ($LASTEXITCODE) {throw 'Demo export failed'}
        python scripts/deck.py
        if ($LASTEXITCODE) {throw 'Slide build failed'}
    } elseif (!(Test-Path -LiteralPath '.media/frame8.png')) {
        python scripts/record.py
        if ($LASTEXITCODE) {throw 'Demo export failed'}
    }
    & ./scripts/voice.ps1
    if ($KeepSlides) {
        python -X utf8 scripts/deck.py --captions-only
        if ($LASTEXITCODE) {throw 'Caption export failed'}
        & ./scripts/office.ps1 -WordFiles @() -Presentations @('Final')
    } else {
        & ./scripts/office.ps1 -WordFiles @('Script') -Presentations @('Final')
    }
    python scripts/film.py
    if ($LASTEXITCODE) {throw 'Video export failed'}
} finally {Pop-Location}
