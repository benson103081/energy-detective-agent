param([string[]]$WordFiles=@('Proposal','Report'),[string[]]$Presentations=@())
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath "$PSScriptRoot\..").Path
$output=Join-Path $root 'deliverables'
$review=Join-Path $root '.media\review'
foreach ($folder in @($output,$review)) {
    $null=New-Item -ItemType Directory -Force -Path $folder
}
if ($WordFiles.Count) {
    $word=New-Object -ComObject Word.Application
    $word.Visible=$false
    $word.DisplayAlerts=0
    try {
        foreach ($name in $WordFiles) {
            $source=if ($name -eq 'Proposal') {$output} else {$review}
            $target=if ($name -eq 'Script') {$review} else {$output}
            $doc=$word.Documents.Open("$source\$name.docx",$false,$true,$false)
            try {
                $doc.Repaginate()
                Write-Output "$name / $($doc.ComputeStatistics(2)) pages"
                $doc.ExportAsFixedFormat("$target\$name.pdf",17,$false,0,0,1,1,0,$true,$true,1,$true,$true,$false)
            } finally {$doc.Close(0)}
        }
    } finally {$word.Quit()}
}
if ($Presentations.Count) {
    $app=New-Object -ComObject PowerPoint.Application
    foreach ($name in $Presentations) {
        $source=if ($name -eq 'Final') {$output} else {$review}
        $deck=$app.Presentations.Open("$source\$name.pptx",-1,0,0)
        try {
            $pdf=if ($name -eq 'Proposal') {'Proposal-slides'} else {$name}
            $deck.SaveAs("$review\$pdf.pdf",32)
            foreach ($slide in $deck.Slides) {
                foreach ($shape in $slide.Shapes) {
                    if ($shape.HasTextFrame -and $shape.TextFrame.HasText) {
                        $t=$shape.TextFrame.TextRange
                        if ($t.BoundHeight -gt ($shape.Height+1) -or $t.BoundWidth -gt ($shape.Width+1)) {
                            throw "$name $($slide.SlideIndex) overflow $($t.BoundWidth)/$($shape.Width) $($t.BoundHeight)/$($shape.Height) $($t.Text)"
                        }
                        if ($t.Text -match '\b[0-9]{10}\b') {
                            throw "Student ID still visible on slide $($slide.SlideIndex)"
                        }
                    }
                }
                if ($name -eq 'Final') {$slide.Export("$root\.media\slide$($slide.SlideIndex).png","PNG",1440,810)}
            }
        } finally {$deck.Saved=-1; $deck.Close()}
    }
}
