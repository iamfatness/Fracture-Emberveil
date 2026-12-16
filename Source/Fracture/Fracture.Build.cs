using UnrealBuildTool;
public class Fracture : ModuleRules {
 public Fracture(ReadOnlyTargetRules target): base(target) {
  PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
  PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","EnhancedInput","GameplayAbilities","GameplayTags","GameplayTasks"});
 }
}
