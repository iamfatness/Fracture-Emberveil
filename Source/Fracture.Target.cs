using UnrealBuildTool;
public class FractureTarget : TargetRules {
 public FractureTarget(TargetInfo target) : base(target) {
  Type = TargetType.Game;
  DefaultBuildSettings = BuildSettingsVersion.Latest;
  ExtraModuleNames.Add("Fracture");
 }
}
