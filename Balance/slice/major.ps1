param([ValidateRange(1,6)][int]$Workers=2,[ValidateRange(0,100000000)][int]$SeedOffset=0)
$ErrorActionPreference='Stop'
$env:EF_WORKERS="$Workers"
$destination=Join-Path $PSScriptRoot ("../../output/balance-"+(Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory $destination | Out-Null
Push-Location $PSScriptRoot
try {
    foreach($split in 'train','reserve'){
        $count=if($split -eq 'train'){60}else{12}
        node ./run.cjs "$destination/$split.jsonl" $count full $split $SeedOffset
        if($LASTEXITCODE){throw "Simulation failed for $split"}
        python ./report.py "$destination/$split.jsonl" | Set-Content "$destination/$split.json" -Encoding utf8NoBOM
        if($LASTEXITCODE){throw "Report failed for $split"}
    }
    python ./matchups.py "$destination/train.jsonl" "$destination/reserve.jsonl" | Set-Content "$destination/matchups.json" -Encoding utf8NoBOM
    if($LASTEXITCODE){throw 'Matchup report failed'}
    Write-Host $destination
} finally { Pop-Location }
