using UnrealBuildTool;
public class Fracture : ModuleRules {
 public Fracture(ReadOnlyTargetRules target): base(target) {
  PrivateDependencyModuleNames.AddRange(new string[]{"Json","Niagara","AnimationCore"});
  if (target.bBuildEditor) {
   PrivateDependencyModuleNames.AddRange(new string[]{"NiagaraEditor","UnrealEd","NiagaraShader","RenderCore","RHI","AssetRegistry"});
   // UE 5.9 exposes lightweight emitter authoring in Niagara's internal headers.
   foreach (var module in new[]{"Niagara","NiagaraShader"})
    PrivateIncludePaths.Add(System.IO.Path.Combine(EngineDirectory,"Plugins/FX/Niagara/Source",module,"Internal"));
  }
  PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
  PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","AudioMixer","InputCore","EnhancedInput","GameplayAbilities","GameplayTags","GameplayTasks"});
 }
}
