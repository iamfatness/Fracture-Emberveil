param([Parameter(Mandatory)][string]$Editor,[Parameter(Mandatory)][string]$Sample,[Parameter(Mandatory)][string]$Court,[Parameter(Mandatory)][string]$Lab)
$ErrorActionPreference='Stop'
$source=(Resolve-Path -LiteralPath $Sample).Path
$review=(Resolve-Path -LiteralPath $Court).Path
if((Get-Content -LiteralPath "$source/GameAnimationSample.uproject" -Raw|ConvertFrom-Json).EngineAssociation -ne '5.9'){throw 'Expected UE 5.9 sample'}
$editorPath=(Resolve-Path -LiteralPath $Editor).Path
if((Split-Path $editorPath -Leaf) -ne 'UnrealEditor-Cmd.exe'){throw 'Use the commandlet executable'}
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../output'))
$resolved=[IO.Path]::GetFullPath($Lab,(Get-Location).Path)
if(-not [string]::Equals((Split-Path $resolved -Parent),$root,[StringComparison]::OrdinalIgnoreCase)){throw 'Use a new directory directly under output'}
$folder=New-Item -ItemType Directory -Path $Lab
$dest=$folder.FullName
@{FileVersion=3;Plugins=@('PythonScriptPlugin','EditorScriptingUtilities','IKRig','PoseSearch','ControlRig','SkeletalMeshModelingTools','AnimationModifierLibrary'|ForEach-Object {@{Name=$_;Enabled=$true}})}|ConvertTo-Json -Depth 4|Set-Content "$dest/FabLab.uproject"
$man='Content/Characters/UEFN_Mannequin'
$hero='Content/Review/vael_basalt_014_06'
foreach($dir in $man,"$man/Animations/Run","$man/Animations/Jump",$hero){
 New-Item -ItemType Directory -Path "$dest/$dir"|Out-Null
}
foreach($dir in 'Meshes','Materials','Textures','Rigs'){
 Copy-Item -LiteralPath "$source/$man/$dir" -Destination "$dest/$man" -Recurse
}
foreach($motion in 'Run_Loop_F','Run_Loop_B','Run_Loop_LL','Run_Loop_RR','Run_Pivot_F_B_Lfoot','Run_Pivot_F_B_Rfoot','Jump_F_Land_Run_Light_Lfoot','Jump_F_Land_Run_Heavy_Lfoot'){
 $type=$motion.Split('_')[0]
 $file="$man/Animations/$type/M_Neutral_$motion.uasset"
 Copy-Item -LiteralPath "$source/$file" -Destination "$dest/$file"
}
foreach($name in 'Vael','Vael_Skeleton'){
 Copy-Item -LiteralPath "$review/$hero/$name.uasset" -Destination "$dest/$hero"
}
Write-Output "Isolated local project $dest/FabLab.uproject"
foreach($script in 'ue_fab_motion','ue_fab_inplace','check_fab_motion','ue_fab_stance','check_fab_stride'){
 $file=Join-Path $PSScriptRoot "$script.py"
 & $editorPath "$dest/FabLab.uproject" -run=pythonscript "-script=$file" -unattended -nop4 -nosplash -nullrhi -nosound *> "$dest/$script.log"
 if($LASTEXITCODE){throw "See $dest/$script.log"}
 $log="$dest/Saved/Logs/FabLab.log"
 if(Select-String $log -Pattern 'LogLinker: Warning:|LogPython: Error:' -Quiet){throw "Check dependencies in $log"}
 if($script -eq 'check_fab_stride'){
  $rows=@(Select-String $log -Pattern 'LogPython: STRIDE stance')
  if($rows.Count -ne 4){throw 'Missing direction checks'}
  $rows|ForEach-Object {$_.Line}
 }
 if($script -eq 'check_fab_motion'){
  $results=@(Select-String $log -Pattern 'LogPython: FABLAB metrics')
  if($results.Count -ne 8){throw 'Missing animation measurements'}
  $results|ForEach-Object {$_.Line}
 }
}
