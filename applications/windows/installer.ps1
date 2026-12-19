param(
    [Parameter(Mandatory)] [string] $Portable,
    [Parameter(Mandatory)] [string] $WixTools,
    [Parameter(Mandatory)] [switch] $TestSign
)
$ErrorActionPreference = 'Stop'
if (!$TestSign) { throw 'This script only produces locally signed test builds.' }
$tools = (Resolve-Path $WixTools).Path
$source = (Resolve-Path $Portable).Path
$version = (Get-Item $source).VersionInfo.ProductVersion
if ($version -notmatch '^\d+\.\d+\.\d+$' -or
    !(Select-String -Path "$PSScriptRoot/Cargo.toml" -SimpleMatch "version = `"$version`"" -Quiet)) {
    throw 'Unexpected application version'
}
$out = "$PSScriptRoot\target\installer"
New-Item -ItemType Directory -Force $out | Out-Null
$app = "$out\birdygo-atlas.exe"
$msi = "$out\BirdyGo-Atlas-$version-x64.msi"
Copy-Item -LiteralPath $source -Destination $app
$rsa=[System.Security.Cryptography.RSACryptoServiceProvider]::new(3072)
$rsa.PersistKeyInCsp=$false
$req=[System.Security.Cryptography.X509Certificates.CertificateRequest]::new('CN=BirdyGo Atlas - Local Test',$rsa,[System.Security.Cryptography.HashAlgorithmName]::SHA256,[System.Security.Cryptography.RSASignaturePadding]::Pkcs1)
$eku=[System.Security.Cryptography.OidCollection]::new()
[void]$eku.Add([System.Security.Cryptography.Oid]::new('1.3.6.1.5.5.7.3.3'))
$req.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509EnhancedKeyUsageExtension]::new($eku,$true))
$cert=$req.CreateSelfSigned([DateTimeOffset]::Now.AddMinutes(-5),[DateTimeOffset]::Now.AddMonths(3))
function Add-TestSignature([string] $Path) {
    $result = Set-AuthenticodeSignature -LiteralPath $Path -Certificate $cert -HashAlgorithm SHA256 -IncludeChain Signer
    if ($result.SignerCertificate.Thumbprint -ne $cert.Thumbprint -or $result.Status -eq 'HashMismatch') {
        throw "Signature failed for $Path"
    }
}

Push-Location $PSScriptRoot
try {
    Add-TestSignature $app
    $notice = 'Copyright (c) 2026 Arne Giacomo Munthe-Kaas'
    $licenseLines = Get-Content ../../LICENSE
    if ($notice -notin $licenseLines) { throw 'Check the original MIT copyright notice' }
    $licenseLines = foreach ($line in $licenseLines) {
        if ($line -eq $notice) {
            'Copyright (c) 2026 bNjtHub - BirdyGo Atlas'
            ''
            'Fugleramme'
        }
        $line
    }
    $licenseLines | Set-Content "$out\LICENSE.txt" -Encoding ascii
    $license = $licenseLines -join '\par '
    "{\rtf1\ansi BirdyGo Atlas\par\par $license\par\par Illustrations Classic - Fugleramme (CC BY-SA 4.0). Voir README.md et Lucide-LICENSE.txt.}" |
        Set-Content "$out\license.rtf" -Encoding ascii
    & "$tools\candle.exe" -nologo "-dVersion=$version" "-dOutput=$out" -out "$out\installer.wixobj" installer.wxs
    if ($LASTEXITCODE) { throw 'WiX compilation failed' }
    & "$tools\light.exe" -nologo -ext WixUIExtension -ext WixUtilExtension -cultures:fr-fr -out $msi "$out\installer.wixobj"
    if ($LASTEXITCODE) { throw 'WiX linking failed' }
    Add-TestSignature $msi
    Get-FileHash $app,$msi | ForEach-Object { "$($_.Hash)  $(Split-Path $_.Path -Leaf)" } |
        Set-Content "$out\SHA256SUMS.txt" -Encoding ascii
    Write-Output $msi
} finally {
    Pop-Location
    $cert.Dispose()
    $rsa.Dispose()
}
