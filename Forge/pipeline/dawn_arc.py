"""Build Vael's Dawn Arc in metres, with the glove pivot at the origin."""
import json
import math
from pathlib import Path
import sys

gold,lit,bronze = "dfa240","ffe499","985126"
blue,night,azure = "203d78","101b36","4776aa"
white,ice,amber = "fff6ce","9acadf","ff770e"
vertices,colors,faces = [],[],[]


def facet(color,*points):
    rgb = [int(color[i:i+2],16)/255 for i in (0,2,4)]
    start = len(vertices)
    for x,y,z in points:
        vertices.append([x/100,y/100,z/100])
        colors.append([v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]+[1])
    for i in range(1,len(points)-1):
        faces.append([start,start+i,start+i+1])


def shaft(profile):
    for (z,r,color),(h,s,_) in zip(profile,profile[1:]):
        for i in range(12):
            a,b = math.tau*i/12,math.tau*(i+1)/12
            facet(color,(r*math.cos(a),r*math.sin(a),z),(r*math.cos(b),r*math.sin(b),z),
                  (s*math.cos(b),s*math.sin(b),h),(s*math.cos(a),s*math.sin(a),h))


shaft([(-32,.1,gold),(-27,4,bronze),(-25,4.5,lit),(-24,3,night),
       (17,3,gold),(18,4.3,bronze),(21,4.3,lit),(22,3.2,blue),
       (40,3.2,gold),(41,5,bronze),(44,5,lit),(45,4.5,night),
       (48,4.5,gold),(50,7,bronze),(64,8,gold),(68,7,lit),(76,3,lit)])
for z in range(-21,17,4):
    shaft([(z,3.01,blue),(z+.7,3.22,night),(z+2,3.02,blue)])
for z in (25,28,36,39):
    shaft([(z,3.21,lit),(z+.55,3.45,gold),(z+1,3.21,gold)])

# Each section runs from inner spine to outer bevel. Build both faces
# and mirror the winding so the two wings read from either team.
def wing(rows,bands):
    for side in (1,-1):
        for face in (1,-1):
            def section(row):
                z,inner,outer,depth = row
                return [(face*depth*height,side*(inner+(outer-inner)*fraction),z)
                        for fraction,height,_ in bands]
            for low,high in zip(rows,rows[1:]):
                a,b = section(low),section(high)
                for i,(_,_,color) in enumerate(bands[:-1]):
                    quad = [a[i],a[i+1],b[i+1],b[i]]
                    facet(color,*(quad if side==face else quad[::-1]))


wing([(36,26,26.25,.15),(44,14,29,3.5),(52,5,32,5.8),
      (64,4,35,7.8),(75,9,36,7.3),(84,20,35,6),(94,27,33,4),(107,31,31.25,.15)],
     [(0,0,bronze),(.10,.85,gold),(.17,1,lit),(.20,.92,night),
      (.28,.82,blue),(.40,.94,azure),(.45,.98,gold),(.50,1,lit),
      (.55,.97,blue),(.68,.91,night),(.71,.98,gold),(.76,.92,ice),
      (.83,.83,white),(.98,.12,lit),(1,0,None)])

# Suspended sun dial and eight rays, raised clear of the enamel.
for face in (1,-1):
    def dial(radius,angle,depth):
        return face*depth,radius*math.cos(angle),68+radius*math.sin(angle)
    def plate(color,*points):
        facet(color,*(points if face==1 else points[::-1]))
    profile = [(18,0,bronze),(17,7,gold),(15,9,lit),(13.8,9,night),(13,8,blue),
               (10.5,8,gold),(9.7,10,lit),(8.6,10,bronze),(8,8,amber),(5,12,lit)]
    for i in range(24):
        a,b = math.tau*i/24,math.tau*(i+1)/24
        for (r,x,color),(s,y,_) in zip(profile,profile[1:]):
            plate(color,dial(r,a,x),dial(r,b,x),dial(s,b,y),dial(s,a,y))
        plate(white,dial(5,a,12),dial(5,b,12),dial(0,0,14))
        if i%3==0:
            tip = dial(31 if i==6 else 23,a,5)
            mid = dial(17,a,10)
            plate(gold,dial(14,a-.18,9),tip,mid)
            plate(lit,mid,tip,dial(14,a+.18,9))

if len(faces)>10000 or not all(math.isfinite(n) for p in vertices for n in p):
    raise ValueError("Invalid Dawn Arc geometry")
for axis,span in zip(zip(*vertices),(.28,.72,1.39)):
    if not math.isclose(max(axis)-min(axis),span):
        raise ValueError("Unexpected Dawn Arc dimensions")
for i,j,k in faces:
    lengths = sorted(math.dist(vertices[a],vertices[b]) for a,b in ((i,j),(j,k),(k,i)))
    if lengths[0]+lengths[1]<=lengths[2]+1e-9:
        raise ValueError("Degenerate Dawn Arc face")
if __name__=="__main__":
    with (Path(sys.argv[1])/"DawnArc.json").open("x") as out:
        json.dump(dict(name="DawnArc",vertices=vertices,colors=colors,faces=faces),out)
    print(len(vertices),"vertices",len(faces),"triangles")
