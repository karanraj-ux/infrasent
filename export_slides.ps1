$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open('C:\Users\kr378\Downloads\InfraSent_SmartMobility.pptx', [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
$outDir = 'C:\Users\kr378\.gemini\antigravity\scratch\civicai\slides_png'
if (!(Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir }
for ($i = 1; $i -le $pres.Slides.Count; $i++) {
    $outPath = Join-Path $outDir "slide_$i.png"
    $pres.Slides.Item($i).Export($outPath, "PNG", 1920, 1080)
    Write-Host "Exported slide $i to $outPath"
}
$pres.Close()
$ppt.Quit()
[System.GC]::Collect()
Write-Host "All slides exported successfully"
