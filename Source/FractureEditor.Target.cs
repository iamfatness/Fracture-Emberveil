using UnrealBuildTool;
public class FractureEditorTarget : TargetRules {
 public FractureEditorTarget(TargetInfo target) : base(target) {
  Type = TargetType.Editor;
  DefaultBuildSettings = BuildSettingsVersion.Latest;
  ExtraModuleNames.Add("Fracture");
 }
}
