# Builds the unsigned MSIX that Partner Center takes: the Store signs it.
# Identity, Publisher and PublisherName come from the product identity page in Partner Center.
param(
    [Parameter(Mandatory)] [string] $Exe,
    [string] $Identity = 'BirdyGo.Atlas.Test',
    [string] $Publisher = 'CN=BirdyGo Atlas Test',
    [string] $PublisherName = 'BirdyGo Atlas Test'
)
$ErrorActionPreference = 'Stop'
$version = (Get-Item $Exe).VersionInfo.ProductVersion
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'Unexpected application version' }
# The Store refuses a version that starts with 0 and keeps the fourth number for itself.
if ($version.StartsWith('0.')) {
    if ($Identity -ne 'BirdyGo.Atlas.Test') { throw 'The Store needs version 1.0.0 or later' }
    $version = '1.0.0'
}
$sdk = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\10.*\x64\makeappx.exe" |
    Sort-Object { [version] $_.Directory.Parent.Name } | Select-Object -Last 1 -ExpandProperty DirectoryName
if (!$sdk) { throw 'Windows SDK not found' }

$out = "$PSScriptRoot\..\target\store"
$root = "$out\package"
if (Test-Path $out) { Remove-Item -Recurse $out }
New-Item -ItemType Directory $root | Out-Null
Copy-Item $Exe "$root\birdygo-atlas.exe"
Copy-Item -Recurse "$PSScriptRoot\Assets" $root
Copy-Item "$PSScriptRoot\..\..\..\LICENSE" "$root\LICENSE.txt"
Copy-Item "$PSScriptRoot\..\icons\LICENSE" "$root\Lucide-LICENSE.txt"
Copy-Item "$PSScriptRoot\..\..\..\assets\artwork\classic\ATTRIBUTION.md" $root
$manifest = Get-Content -Raw "$PSScriptRoot\AppxManifest.xml"
$values = @{ Identity = $Identity; Publisher = $Publisher; PublisherName = $PublisherName; Version = "$version.0" }
foreach ($key in $values.Keys) {
    $manifest = $manifest.Replace("{$key}", [Security.SecurityElement]::Escape($values[$key]))
}
Set-Content -Encoding utf8 "$root\AppxManifest.xml" $manifest

& "$sdk\makepri.exe" createconfig /cf "$out\priconfig.xml" /dq fr-FR /o | Out-Null
if ($LASTEXITCODE) { throw 'makepri createconfig failed' }
# One resource file: split ones only suit bundles.
[xml] $config = Get-Content "$out\priconfig.xml"
$packaging = $config.SelectSingleNode('//packaging')
if ($packaging) { [void] $packaging.ParentNode.RemoveChild($packaging); $config.Save("$out\priconfig.xml") }
& "$sdk\makepri.exe" new /pr $root /cf "$out\priconfig.xml" /mn "$root\AppxManifest.xml" /of "$root\resources.pri" /o | Out-Null
if ($LASTEXITCODE) { throw 'makepri new failed' }
$msix = "$out\BirdyGo-Atlas-$version-x64.msix"
& "$sdk\makeappx.exe" pack /d $root /p $msix /o | Out-Null
if ($LASTEXITCODE) { throw 'makeappx failed' }
Write-Output (Resolve-Path $msix).Path
