param([string]$CacheDirectory = (Join-Path $PSScriptRoot '../.cache/cc7'))
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$siteRoot = Split-Path $PSScriptRoot -Parent
$dataDirectory = Join-Path $siteRoot 'data/cc7'
New-Item -ItemType Directory -Force $CacheDirectory, $dataDirectory | Out-Null
function Get-Source([string]$Url, [string]$FileName) {
    $target = Join-Path $CacheDirectory $FileName
    if (-not (Test-Path -LiteralPath $target)) { Invoke-WebRequest -Uri $Url -OutFile $target }
    return (Resolve-Path -LiteralPath $target).Path
}
function Read-ZipText([string]$ArchivePath, [string]$Member) {
    $archive = [System.IO.Compression.ZipFile]::OpenRead($ArchivePath)
    try {
        $reader = [System.IO.StreamReader]::new($archive.GetEntry($Member).Open())
        try { return $reader.ReadToEnd() } finally { $reader.Dispose() }
    } finally { $archive.Dispose() }
}
$stationPath = Get-Source 'https://dataportal.orr.gov.uk/media/ootlf0cn/table-6329-station-attributes-for-all-mainline-stations.ods' 'station_attributes.ods'
[xml]$document = Read-ZipText $stationPath 'content.xml'
$namespaces = [System.Xml.XmlNamespaceManager]::new($document.NameTable)
$tableNamespace = 'urn:oasis:names:tc:opendocument:xmlns:table:1.0'
$namespaces.AddNamespace('table', $tableNamespace)
$namespaces.AddNamespace('text', 'urn:oasis:names:tc:opendocument:xmlns:text:1.0')
$sheet = $document.SelectNodes('//table:table', $namespaces) | Where-Object { $_.GetAttribute('name', $tableNamespace) -eq '6329_station_attributes' }
if (-not $sheet) { throw 'Expected station worksheet missing' }
$rows = @(foreach ($row in $sheet.SelectNodes('table:table-row', $namespaces)) {
    $cells = @(foreach ($cell in $row.SelectNodes('table:table-cell', $namespaces)) {
        $repeatText = $cell.GetAttribute('number-columns-repeated', $tableNamespace)
        # Only the first 17 source columns are relevant. Bound repeated trailing blanks.
        $repeat = if ($repeatText) { [Math]::Min([int]$repeatText, 30) } else { 1 }
        $text = ($cell.SelectNodes('text:p', $namespaces) | ForEach-Object { $_.InnerText }) -join ' '
        for ($index = 0; $index -lt $repeat; $index++) { $text }
    })
    if (($cells -join '').Trim()) { ,$cells }
})
if ($rows[0][0] -notmatch '31 March 2026') { throw 'ORR reference date changed; review snapshot labels before rebuilding' }
$header = $rows | Where-Object { $_[0] -eq 'Station name' } | Select-Object -First 1
if ($header[11] -ne 'Ordnance Survey grid: Easting' -or $header[12] -ne 'Ordnance Survey grid: Northing') { throw 'ORR column layout changed' }
$stations = @($rows | Where-Object { $_[3] -eq 'Wales' } | ForEach-Object {
    [ordered]@{ station_name=$_[0]; national_location_code=$_[1]; crs_code=$_[2]; region=$_[3];
        area_name=$_[4]; area_code=$_[6]; easting=[double]$_[11]; northing=[double]$_[12];
        operator=$_[13]; snapshot='2026-03-31' }
})
if ($stations.Count -ne 223) { throw 'Unexpected Welsh station count' }
ConvertTo-Json -InputObject $stations -Depth 5 -Compress | Set-Content -Encoding utf8 (Join-Path $dataDirectory 'wales_station_grid_references.json')
$censusPath = Get-Source 'https://www.nomisweb.co.uk/output/census/2021/census2021-ts006.zip' 'census2021-ts006.zip'
$metadata = Read-ZipText $censusPath 'metadata/ts006-2021-2.txt'
$metadata | Set-Content -Encoding utf8 (Join-Path $dataDirectory 'ts006_metadata.txt')
$density = @((Read-ZipText $censusPath 'census2021-ts006-ltla.csv' | ConvertFrom-Csv) |
    Where-Object { $_.'geography code' -like 'W*' } | ForEach-Object {
        [ordered]@{ area_code=$_.'geography code'; area_name=$_.geography; year=[int]$_.date;
            population_density=[double]::Parse($_.'Population Density: Persons per square kilometre; measures: Value', [Globalization.CultureInfo]::InvariantCulture) }
    })
if ($density.Count -ne 22) { throw 'Unexpected Welsh Census geography count' }
ConvertTo-Json -InputObject $density -Depth 4 | Set-Content -Encoding utf8 (Join-Path $dataDirectory 'wales_population_density.json')
$density | ForEach-Object { [pscustomobject]$_ } | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $dataDirectory 'wales_population_density.csv')
$boundaryUrl = 'https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Local_Authority_Districts_December_2021_UK_BUC_2022/FeatureServer/0/query?where=LAD21CD%20like%20%27W%25%27&outFields=LAD21CD,LAD21NM,LAD21NMW&outSR=4326&f=geojson'
Invoke-WebRequest -Uri $boundaryUrl -OutFile (Join-Path $dataDirectory 'wales_local_authorities.geojson')
Write-Output 'Saved official inputs. Run node scripts/build_cc7.cjs after installing proj4@2.12.1.'
