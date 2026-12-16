param([ValidateRange(1,6)][int]$Workers=2)
$ErrorActionPreference='Stop'
$env:EF_WORKERS="$Workers"
Set-Location $PSScriptRoot
foreach($split in 'train','reserve'){
    $count=if($split -eq 'train'){60}else{12}
    node ./run.cjs "./$split.jsonl" $count full $split
    if($LASTEXITCODE){throw "Simulation failed for $split"}
    python ./report.py "./$split.jsonl" | Set-Content "./$split.json" -Encoding utf8NoBOM
    if($LASTEXITCODE){throw "Report failed for $split"}
}
