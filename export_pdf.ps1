$pptPath = 'C:\Users\kr378\Downloads\CivicProof_Colossus_Final_Winning.pptx'
$pdfPath = 'C:\Users\kr378\Downloads\test_export.pdf'

try {
    $ppt = New-Object -ComObject PowerPoint.Application
    $presentation = $ppt.Presentations.Open($pptPath, [Microsoft.Office.Core.MsoTriState]::msoTrue, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
    # 32 is ppSaveAsPDF
    $presentation.SaveAs($pdfPath, 32)
    $presentation.Close()
    $ppt.Quit()
    Write-Output "PDF_EXPORT_SUCCESS"
} catch {
    Write-Output "ERROR: $($_.Exception.Message)"
}
