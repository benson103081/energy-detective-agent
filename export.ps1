param([switch]$KeepSlides)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    $env:PYTHONUTF8='1'
    if (!$KeepSlides) {
        python record.py
        if ($LASTEXITCODE) {throw 'Demo export failed'}
        python deck.py
        if ($LASTEXITCODE) {throw 'Slide build failed'}
    } elseif (!(Test-Path -LiteralPath '.media/frame8.png')) {
        python record.py
        if ($LASTEXITCODE) {throw 'Demo export failed'}
    }
    & ./voice.ps1
    if ($KeepSlides) {
        if (!(Test-Path -LiteralPath '.media/review/Final.srt')) {
            python -X utf8 -c "from deck import captions, Path; captions([r.split('|') for r in Path('talk.txt').read_text(encoding='utf8').splitlines()])"
            if ($LASTEXITCODE) {throw 'Caption export failed'}
        }
        & ./scripts/office.ps1 -WordFiles @() -Presentations @('Final')
    } else {
        & ./scripts/office.ps1 -WordFiles @('Script') -Presentations @('Final')
    }
    python film.py
    if ($LASTEXITCODE) {throw 'Video export failed'}
} finally {Pop-Location}
