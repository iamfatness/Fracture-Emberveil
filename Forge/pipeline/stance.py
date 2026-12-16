"""Bounded pelvis offsets for offline in-place run loops. Values in cm."""
import math


def stance_offsets(feet, step, radius=8.0):
    """Solve one regularised least squares path for both feet with fixed endpoints."""
    if len(feet)!=2 or len(feet[0])!=len(feet[1]) or len(feet[0])<3:
        raise ValueError("Expected two complete ankle tracks")
    if not 0<radius<=10 or not all(math.isfinite(v) for leg in feet for p in leg for v in p):
        raise ValueError("Invalid measurements")
    if len(step)!=2 or not all(math.isfinite(v) for v in step):
        raise ValueError("Invalid ground velocity")
    n=len(feet[0])
    # Damping on the absolute correction and on consecutive changes.
    diag=[.065]*n
    weight=[.18]*n
    rhs=[[0.0]*n for _ in range(2)]
    for i in range(1,n):
        for leg in feet:
            a,b=leg[i-1],leg[i]
            contact=max(0.,min(1.,(14-max(a[2],b[2]))/4))
            weight[i]+=contact
            for axis in range(2):
                target=(a[axis]-b[axis]-step[axis])*contact
                rhs[axis][i]+=target
                rhs[axis][i-1]-=target
        diag[i]+=weight[i]
        diag[i-1]+=weight[i]
    for i in range(2,n-1):
        ratio=weight[i]/diag[i-1]
        diag[i]-=ratio*weight[i]
        for row in rhs:
            row[i]+=ratio*row[i-1]
    for row in rhs:
        row[0]=row[-1]=0.
        for i in range(n-2,0,-1):
            row[i]=(row[i]+weight[i+1]*row[i+1])/diag[i]
    def bound(x,y):
        # A smooth limit avoids a kink when the offset approaches its bound.
        r=math.hypot(x,y)/radius
        s=math.tanh(r)/r if r else 1.
        return (x*s,y*s)
    return [bound(x,y) for x,y in zip(*rhs)]
