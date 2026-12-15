using UnrealBuildTool;
public class FractureServerTarget : TargetRules {
 public FractureServerTarget(TargetInfo target) : base(target) {
  Type = TargetType.Server;
  DefaultBuildSettings = BuildSettingsVersion.Latest;
  ExtraModuleNames.Add("Fracture");
 }
}
