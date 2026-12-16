"""Original articulated first-person fan. Local Z runs up from the grasp."""
import json
import math
from pathlib import Path
import sys

def build(root):
    root.mkdir(exist_ok=False)
    verts,colors,faces=[],[],[]
    def paint(tone,*points):
        rgb=[int(tone[i:i+2],16)/255 for i in (0,2,4)]
        start=len(verts)
        for point in points:
            verts.append([v/100 for v in point])
            colors.append([v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]+[1])
        for i in range(1,len(points)-1):
            faces.append((start,start+i,start+i+1))
    def save(name):
        with (root/(name+".json")).open("x") as out:
            json.dump(dict(name=name,vertices=verts,colors=colors,faces=faces),out)
        verts.clear()
        colors.clear()
        faces.clear()
    gold,shine,dark,red,fire,cream="cc782c","ffdb75","251936","ba153d","ff4933","fff0c2"
    for i in range(16):
        a,b=[math.tau*j/16 for j in (i,i+1)]
        def ring(r,z,t):
            return r*math.cos(t),r*math.sin(t),z
        grip=[(-14,.1,shine),(-11,4,gold),(-9,4,shine),(-8,3,dark),
              (8,3,shine),(9,4,gold),(11,4,red),(15,3,gold),(18,.1,cream)]
        for (z,r,c),(h,s,_) in zip(grip,grip[1:]):
            paint(c,ring(r,z,a),ring(r,z,b),ring(s,h,b),ring(s,h,a))
        for side in (1,-1):
            def dial(r,x,t):
                return x*side,r*math.cos(t),12+r*math.sin(t)
            band=[(6,0,gold),(5,4,shine),(4,4,dark),(3,4.2,red),(2,5,fire),(0,6,cream)]
            for (r,x,c),(s,y,_) in zip(band,band[1:]):
                q=[dial(r,x,a),dial(r,x,b),dial(s,y,b),dial(s,y,a)]
                paint(c,*(q if side>0 else q[::-1]))
    save("FanHub")
    rows=[(0,1,.6),(12,2.1,1.1),(21,4.9,1.8),(31,6.5,2.1),(39,4.2,1.2),(50,.08,.04)]
    for face in (1,-1):
        for side in (1,-1):
            def section(row):
                z,w,x=row
                return [(face*x*d,side*w*k,z) for k,d in
                        [(0,1),(.13,.93),(.24,.82),(.68,.53),(.78,.61),(.89,.51),(1,0)]]
            for j,(low,high) in enumerate(zip(rows,rows[1:])):
                c=[shine if j<2 else cream,dark,red if side==face else fire,dark,gold,shine]
                u,v=section(low),section(high)
                for k,tone in enumerate(c):
                    q=[u[k],u[k+1],v[k+1],v[k]]
                    paint(tone,*(q if side==face else q[::-1]))
            q=[(face*2.2,0,19),(face*2.3,side*2.7,29),(face*2.2,0,37)]
            paint(gold if face==side else cream,*(q if side==face else q[::-1]))
    save("FanLeaf")

if __name__=="__main__":
    build(Path(sys.argv[1]))
