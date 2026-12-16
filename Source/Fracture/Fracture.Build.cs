using UnrealBuildTool;
public class Fracture : ModuleRules {
 public Fracture(ReadOnlyTargetRules target): base(target) {
  PrivateDependencyModuleNames.Add("Json");
  PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
  PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","EnhancedInput","GameplayAbilities","GameplayTags","GameplayTasks"});
 }
}
