param([string]$Dossier)

# OCR integre a Windows (francais). Ecrit un fichier .txt a cote de chaque .png
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
[void][Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
[void][Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Globalization.Language, Windows.Foundation, ContentType = WindowsRuntime]

$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]

function Wait-Operation($Operation, $Type) {
    $tache = $asTask.MakeGenericMethod($Type).Invoke($null, @($Operation))
    $tache.Wait()
    $tache.Result
}

$langue = New-Object Windows.Globalization.Language 'fr-FR'
$moteur = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($langue)
if ($null -eq $moteur) { throw 'OCR francais absent de Windows' }

foreach ($image in Get-ChildItem $Dossier -Filter *.png) {
    $fichier = Wait-Operation ([Windows.Storage.StorageFile]::GetFileFromPathAsync($image.FullName)) ([Windows.Storage.StorageFile])
    $flux = Wait-Operation ($fichier.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $decodeur = Wait-Operation ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($flux)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bitmap = Wait-Operation ($decodeur.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $resultat = Wait-Operation ($moteur.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
    $lignes = $resultat.Lines | ForEach-Object { $_.Text }
    [IO.File]::WriteAllLines([IO.Path]::ChangeExtension($image.FullName, '.txt'), [string[]]$lignes)
    $flux.Dispose()
}