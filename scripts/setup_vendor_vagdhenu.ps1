# Clone Vāgdhenu (blobless) into vendor/
$Root = Split-Path $PSScriptRoot -Parent
$Dest = if ($env:SVAVANI_VAGDHENU_ROOT) { $env:SVAVANI_VAGDHENU_ROOT } else { Join-Path $Root "vendor\vagdhenu" }
if (Test-Path (Join-Path $Dest ".git")) {
  Write-Host "Already cloned: $Dest"
} else {
  New-Item -ItemType Directory -Force -Path (Split-Path $Dest) | Out-Null
  git clone --filter=blob:none --depth 1 https://github.com/prathoshap/vagdhenu.git $Dest
}
Write-Host "Set SVAVANI_VAGDHENU_ROOT=$Dest"
