$pptPath = 'C:\Users\kr378\Downloads\InfraSent_SmartMobility.pptx'
$pdfPath = 'C:\Users\kr378\Downloads\NitroXSpark_SmartMobility.pdf'

try {
    $ppt = New-Object -ComObject PowerPoint.Application
    $presentation = $ppt.Presentations.Open($pptPath, [Microsoft.Office.Core.MsoTriState]::msoTrue, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
    # 32 is ppSaveAsPDF
    $presentation.SaveAs($pdfPath, 32)
    $presentation.Close()
    $ppt.Quit()
    Write-Output "CONVERT_SUCCESS: $pdfPath"
} catch {
    Write-Output "ERROR: $($_.Exception.Message)"
}
