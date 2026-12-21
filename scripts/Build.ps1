param([switch]$Setup,[switch]$Capture)
$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
Set-Location (Split-Path $PSScriptRoot)
function Invoke-FractureTool($Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE) { throw "$Program $Arguments exited with $LASTEXITCODE" }
}
$py=if ($IsWindows -or $env:OS -eq 'Windows_NT'){'.venv/Scripts/python.exe'}else{'.venv/bin/python'}
if ($Setup) {
    Invoke-FractureTool git @('lfs','install','--local')
    if (!(Test-Path $py)) { Invoke-FractureTool python @('-m','venv','.venv') }
    Invoke-FractureTool $py @('-m','pip','install','playwright==1.66.0')
    Invoke-FractureTool $py @('-m','playwright','install','--only-shell','chromium')
    Invoke-FractureTool npm @('--prefix','Forge','ci')
}
New-Item -ItemType Directory -Force output | Out-Null
Invoke-FractureTool $py @('Web/build.py')
Invoke-FractureTool npm @('--prefix','Forge','run','build')
foreach ($file in Get-ChildItem Tests/*.cjs) { Invoke-FractureTool node @($file.FullName) }
Invoke-FractureTool node @('Balance/slice/check.cjs')
foreach ($file in 'Balance/tempo/verify.py','Balance/slice/test_replay.py','Balance/slice/test_session.py','Native/test_smoke.py','Forge/pipeline/test_intake.py','Forge/pipeline/test_stance.py','Forge/pipeline/test_ue_court.py','Playtest/test_feedback.py','Tests/sound.py','Tests/roster.py','Tests/render.py','Tests/replay.py','Tests/mastery.py','Forge/tests/competitive.py','Tests/entry.py') {
    Invoke-FractureTool $py @($file)
}
Invoke-FractureTool $py @('Tests/horizon.py','output/horizon','--software')
if ($Capture) {
    Invoke-FractureTool $py @('Tests/capture.py','v014')
    Invoke-FractureTool $py @('Tests/capture.py','v014','--video')
}
