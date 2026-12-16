[CmdletBinding()]
param(
    [ValidateSet("Rules","Editor","Game","Server","Package","Smoke","Drill","Host","Join")]
    [string]$Action = "Rules",
    [string]$EngineRoot = $env:UE_ROOT,
    [string]$Address = "127.0.0.1:7777",
    [switch]$VaelReview,
    [int]$VaelReviewYaw = -90,
    [switch]$CourtReview,
    [int]$CourtReviewYaw = 0
)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot
$project = Join-Path $root Fracture.uproject
Push-Location $root
try {
    if ($Action -eq "Rules") {
        $locator = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
        $vs = & $locator -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
        if (!$vs) { throw "MSVC x64 workload missing" }
        $out = New-Item -ItemType Directory -Force Intermediate/Rules
        foreach ($test in "Tests/round.cpp","Native/RulesTest.cpp","Native/RoutesTest.cpp","Native/MotionTest.cpp","Native/AudioTest.cpp","Native/TimingTest.cpp") {
            $exe = Join-Path $out ([IO.Path]::GetFileNameWithoutExtension($test) + ".exe")
            $obj = [IO.Path]::ChangeExtension($exe,"obj")
            $command = 'call "{0}\Common7\Tools\VsDevCmd.bat" -arch=x64 -no_logo && cl.exe /nologo /W4 /WX /EHsc /std:c++17 "{1}" /Fo"{2}" /Fe"{3}"' -f $vs,$test,$obj,$exe
            & cmd.exe /d /c $command
            if ($LASTEXITCODE) { throw "Compilation failed for $test" }
            & $exe
            if ($LASTEXITCODE) { throw "Test failed for $test" }
            Write-Host "Passed $test"
        }
        return
    }
    if (!$EngineRoot) {
        # Only use complete Launcher installs. Prefer an explicit path when multiple engines coexist.
        $manifests = "$env:ProgramData/Epic/EpicGamesLauncher/Data/Manifests"
        $engines = @(Get-ChildItem "$manifests/*.item" -ErrorAction SilentlyContinue | ForEach-Object {
            $entry = Get-Content -LiteralPath $_.FullName -Raw | ConvertFrom-Json
            if ($entry.AppName -like 'UE_5.*' -and !$entry.bIsIncompleteInstall -and
                (Test-Path "$($entry.InstallLocation)/Engine/Binaries/Win64/UnrealEditor.exe")) {
                $entry.InstallLocation
            }
        } | Sort-Object -Unique)
        if ($engines.Count -eq 1) { $EngineRoot = $engines[0] }
    }
    if (!$EngineRoot -or !(Test-Path "$EngineRoot/Engine/Build/BatchFiles/Build.bat")) {
        throw "Set UE_ROOT to your UE5 install (parent of Engine). Dedicated Server requires a source build."
    }
    $batch = "$EngineRoot/Engine/Build/BatchFiles"
    if ($Action -eq "Smoke") {
        & python "$PSScriptRoot/smoke.py" "$EngineRoot/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    } elseif ($Action -eq "Package") {
        # Unreal may return success after substituting the default material.
        $shaderFailure = $null
        & "$batch/RunUAT.bat" BuildCookRun "-project=$project" -nop4 -unattended -utf8output -platform=Win64 -clientconfig=Development -build -cook -map=/Engine/Maps/Entry -stage -pak -archive "-archivedirectory=$root/Saved/WindowsDev" 2>&1 | ForEach-Object {
            if ($_ -match "Failed to compile Material /Game/|Cooking a material resource .*doesn.t have a valid ShaderMap") {
                $shaderFailure = $_.ToString()
            }
            $_
        }
        if ($shaderFailure) { throw "Invalid cooked material. $shaderFailure" }
    } elseif ($Action -in "Drill","Host","Join") {
        $editor = "$EngineRoot/Engine/Binaries/Win64/UnrealEditor.exe"
        $reviewArgs = @()
        if ($VaelReview) { $reviewArgs = @("-VaelReview","-VaelReviewYaw=$VaelReviewYaw") }
        if ($CourtReview) { $reviewArgs += @("-CourtReview","-CourtReviewYaw=$CourtReviewYaw") }
        if ($Action -eq "Drill") {
            & $editor $project /Engine/Maps/Entry -game -windowed -ResX=1280 -ResY=720 "-trace=cpu,frame,gpu" @reviewArgs
        } elseif ($Action -eq "Host") {
            & $editor $project /Engine/Maps/Entry -server -port=7777 -log "-trace=cpu,frame,net"
        } else {
            & $editor $project $Address -game -windowed -ResX=1280 -ResY=720 "-trace=cpu,frame,gpu,net" @reviewArgs
        }
    } else {
        $target = if ($Action -eq "Game") {"Fracture"} else {"Fracture$Action"}
        & "$batch/Build.bat" $target Win64 Development "-Project=$project" -WaitMutex
    }
    if ($LASTEXITCODE) { throw "$Action failed with exit code $LASTEXITCODE" }
} finally {
    Pop-Location
}
