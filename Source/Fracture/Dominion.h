#pragma once
namespace FractureRules {
struct Round {
 float Score[2]={0,0};
 int Winner=-1;
 static bool Supported(int Count){return Count==3||Count==5||Count==6;}
 void Tick(float Seconds,int Sun,int Moon){
  if(Winner!=-1||Seconds<=0||Sun==Moon)return;
  int Team=Sun>Moon?0:1;
  Score[Team]+=Seconds*(Sun&&Moon?1.25f:3.f);
  if(Score[Team]>=100.f){Score[Team]=100.f;Winner=Team;}
 }
};
}
