# Local private browser archive. Run after Build.ps1 from a clean checkout.
[CmdletBinding()]
param([switch]$Software)
$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    $revision=git rev-parse --short HEAD
    if($LASTEXITCODE -or !$revision){throw 'Missing Git revision'}
    $status=git status --porcelain
    if($LASTEXITCODE -or $status){throw 'Archive requires a clean checkout'}
    $folder="output/Fracture-0.14-$revision"
    $check="output/check-$revision"
    foreach($path in $folder,$check,"$folder.zip"){
        if(Test-Path -LiteralPath $path){throw "Existing evidence at $path"}
    }
    # Regenerate the offline payload so it cannot silently reuse a previous checkout.
    & .venv/Scripts/python.exe Web/build.py
    if($LASTEXITCODE){throw 'Web source generation failed'}
    git diff --exit-code --quiet -- Web
    if($LASTEXITCODE){throw 'Generated Web files diverge from the release revision'}
    npm --prefix Forge run build
    if($LASTEXITCODE){throw 'Offline build failed'}
    git diff --exit-code --quiet -- Forge
    if($LASTEXITCODE){throw 'Forge files diverge from the release revision'}
    $html='Emberveil-Competitive-v014.html'
    New-Item -ItemType Directory -Path $folder | Out-Null
    Copy-Item "Forge/build/$html",Playtest/feedback.html,Web/three-LICENSE.txt,Forge/motion/READMEFIRST.txt $folder
    (Get-Content scripts/PLAY.txt -Raw).Replace('{revision}',$revision).TrimEnd() | Set-Content "$folder/PLAY.txt"
    Compress-Archive -Path "$folder/*" -DestinationPath "$folder.zip"
    Expand-Archive -LiteralPath "$folder.zip" -DestinationPath $check
    foreach($item in Get-ChildItem $folder -File){
        if((Get-FileHash $item.FullName).Hash -ne (Get-FileHash "$check/$($item.Name)").Hash){throw "Archive mismatch for $item"}
    }
    $options = @()
    if ($Software) { $options += '--software' }
    & .venv/Scripts/python.exe Tests/roundtrip.py "$check/$html" @options
    if($LASTEXITCODE){throw 'Offline round or rematch failed'}
    Get-FileHash "$folder.zip" | Format-List Path,Hash
} finally {
    Pop-Location
}
