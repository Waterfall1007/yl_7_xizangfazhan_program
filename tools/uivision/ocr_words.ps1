param(
    [Parameter(Mandatory = $true)][string]$ImagePath,
    [Parameter(Mandatory = $true)][string]$OutJson,
    [string]$Lang = 'zh-Hans-CN'
)

# Windows.Media.Ocr -> per-word bounding boxes as JSON.
# Emits: { image, width, height, lines: [ { text, x, y, w, h, words: [...] } ] }

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]

function Await($op, $type) {
    $t = $asTaskGeneric.MakeGenericMethod($type)
    $n = $t.Invoke($null, @($op))
    $n.Wait(-1) | Out-Null
    $n.Result
}

[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
[Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime] | Out-Null
[Windows.Storage.Streams.IRandomAccessStream, Windows.Storage, ContentType = WindowsRuntime] | Out-Null

$engine = $null
try {
    $language = New-Object Windows.Globalization.Language $Lang
    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($language)
} catch { }
if (-not $engine) { $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages() }
if (-not $engine) { throw 'no OCR engine available' }

$full = (Resolve-Path -LiteralPath $ImagePath).ProviderPath
$bytes = [System.IO.File]::ReadAllBytes($full)
$ms = New-Object System.IO.MemoryStream
$ms.Write($bytes, 0, $bytes.Length)
$ms.Position = 0
$ras = [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($ms)

$decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($ras)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$result = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])

$lines = New-Object System.Collections.ArrayList
foreach ($line in $result.Lines) {
    $words = New-Object System.Collections.ArrayList
    $minX = [double]::MaxValue; $minY = [double]::MaxValue
    $maxX = 0.0; $maxY = 0.0
    foreach ($word in $line.Words) {
        $r = $word.BoundingRect
        [void]$words.Add([pscustomobject]@{
                text = $word.Text
                x    = [math]::Round($r.X, 1)
                y    = [math]::Round($r.Y, 1)
                w    = [math]::Round($r.Width, 1)
                h    = [math]::Round($r.Height, 1)
            })
        if ($r.X -lt $minX) { $minX = $r.X }
        if ($r.Y -lt $minY) { $minY = $r.Y }
        if (($r.X + $r.Width) -gt $maxX) { $maxX = $r.X + $r.Width }
        if (($r.Y + $r.Height) -gt $maxY) { $maxY = $r.Y + $r.Height }
    }
    if ($words.Count -eq 0) { continue }
    [void]$lines.Add([pscustomobject]@{
            text  = $line.Text
            x     = [math]::Round($minX, 1)
            y     = [math]::Round($minY, 1)
            w     = [math]::Round($maxX - $minX, 1)
            h     = [math]::Round($maxY - $minY, 1)
            words = $words
        })
}

$payload = [pscustomobject]@{
    image  = $full
    width  = [int]$decoder.PixelWidth
    height = [int]$decoder.PixelHeight
    engine = $engine.RecognizerLanguage.LanguageTag
    lines  = $lines
}

$json = $payload | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText($OutJson, $json, (New-Object System.Text.UTF8Encoding $false))
Write-Output ("ocr ok: {0} lines, {1}x{2}, engine={3}" -f $lines.Count, $payload.width, $payload.height, $payload.engine)
