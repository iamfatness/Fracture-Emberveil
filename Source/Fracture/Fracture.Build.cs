using UnrealBuildTool;
public class Fracture : ModuleRules {
 public Fracture(ReadOnlyTargetRules target): base(target) {
  PrivateDependencyModuleNames.Add("Json");
  PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
  PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","AudioMixer","InputCore","EnhancedInput","GameplayAbilities","GameplayTags","GameplayTasks"});
 }
}
