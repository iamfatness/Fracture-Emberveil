#include "../Source/Fracture/Dominion.h"
#include <cassert>
int main(){
 using FractureRules::Round;
 for(int i=0;i<=12;++i)assert(Round::Supported(i)==(i==3||i==5||i==6));
 Round r;
 r.Tick(1,true,false);r.Tick(1,false,false);r.Tick(10,true,true);
 assert(r.Score[0]==3&&r.Score[1]==0);
 r.Tick(34,false,true);r.Tick(50,true,false);
 assert(r.Score[0]==3&&r.Score[1]==100&&r.Winner==1);
}
