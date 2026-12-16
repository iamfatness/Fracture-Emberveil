param([string]$Before='v013',[string]$After='v014')
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
foreach($name in 'lobby','Vael5','Sera5','Tala5','Vael6'){
    $left="output/playwright/$Before/video/$name.jpg"
    $right="output/playwright/$After/video/$name.jpg"
    if(!(Test-Path $left) -or !(Test-Path $right)){throw "Missing view $name"}
    & ffmpeg -loglevel error -y -i $left -i $right -filter_complex hstack=inputs=2 -frames:v 1 "output/$name-comparison.png"
    if($LASTEXITCODE){throw "Comparison failed $name"}
}
