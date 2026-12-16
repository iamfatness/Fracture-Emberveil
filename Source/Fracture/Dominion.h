#pragma once
namespace FractureRules {
enum Control : unsigned char { Open, Stalled, SunControl, MoonControl, SunAdvantage, MoonAdvantage };

inline Control PointState(int Sun,int Moon) {
 if(Sun==Moon)return Sun ? Stalled : Open;
 if(Sun>Moon)return Moon ? SunAdvantage : SunControl;
 return Sun ? MoonAdvantage : MoonControl;
}
struct Round {
 float Score[2]={0,0};
 int Winner=-1;
 static bool Supported(int Count){return Count==3||Count==5||Count==6;}
 void Tick(float Seconds,int Sun,int Moon){
  const Control State=PointState(Sun,Moon);
  if(Winner!=-1||Seconds<=0||State==Open||State==Stalled)return;
  int Team=(State==SunControl||State==SunAdvantage)?0:1;
  Score[Team]+=Seconds*(State==SunAdvantage||State==MoonAdvantage?1.25f:3.f);
  if(Score[Team]>=100.f){Score[Team]=100.f;Winner=Team;}
 }
};
}
