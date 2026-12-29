# Installs the unpacked package, starts it on the offline demo and checks that the wallpaper is one
# Windows keeps: MSIX hides a package's own registry writes from the rest of the session.
$ErrorActionPreference = 'Stop'
$key = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock'
if (!(Test-Path $key)) { New-Item $key | Out-Null }
Set-ItemProperty $key AllowDevelopmentWithoutDevLicense 1 -Type DWord
Add-AppxPackage -Register "$PSScriptRoot\..\target\store\package\AppxManifest.xml"
$package = Get-AppxPackage justcodeit.BirdyGoAtlas
try {
    $state = "$env:LOCALAPPDATA\Packages\$($package.PackageFamilyName)\LocalState"
    New-Item -ItemType Directory -Force $state | Out-Null
    [IO.File]::WriteAllText("$state\atlas.txt", 'demo')
    Start-Process "shell:AppsFolder\$($package.PackageFamilyName)!Atlas"
    $expected = "$state\BirdyGo.png"
    foreach ($i in 1..60) {
        Start-Sleep 1
        $wallpaper = (Get-ItemProperty 'HKCU:\Control Panel\Desktop').Wallpaper
        if ($wallpaper -eq $expected) { break }
    }
    Write-Host "Running: $((Get-Process birdygo-atlas -ErrorAction SilentlyContinue).Path)"
    Write-Host "LocalState: $((Get-ChildItem $state).Name -join ', ')"
    Write-Host "Wallpaper: $wallpaper"
    if (!(Test-Path $expected)) { throw 'The packaged app wrote no wallpaper' }
    if ($wallpaper -ne $expected) { throw 'Windows did not keep the wallpaper' }
} finally {
    Get-Process birdygo-atlas -ErrorAction SilentlyContinue | Stop-Process
    $package | Remove-AppxPackage
}
