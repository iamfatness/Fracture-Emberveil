"""Capture a cooked Development match without creating a desktop game window."""
from pathlib import Path
import argparse
import array
import math
import re
from collections import Counter
import struct
import subprocess
import uuid


POINT_RADIUS_CM = 625


def wave_entries(text, moon):
    """Report first living point entry after each individual wave, before the replay."""
    starts, entries = 0, []
    last_hp = pending = None
    count = 0
    for line in text.split("Court result 1 ",1)[0].splitlines():
        if "Court approach " not in line:
            continue
        frame,team,x,y,hp,*_ = map(float,line.split("Court approach ",1)[1].split())
        count += 1
        if (frame!=count or team!=int(moon) or not 0<=hp<=320 or not math.isfinite(math.hypot(x,y))):
            raise ValueError("Invalid wave samples")
        if hp<=0:
            pending = None
        elif last_hp==0:
            starts += 1
            pending = frame
        if pending and math.hypot(x,y)<POINT_RADIUS_CM:
            entries.append(int(frame-pending))
            pending = None
        last_hp = hp
    if not entries:
        raise ValueError("No living return to the objective")
    return dict(respawns=starts,pointEntryFrames=entries)


def check_return(text, moon):
    rows = [tuple(map(float,line.split())) for line in re.findall(r"Court return ([^\r\n]+)",text)]
    if len(rows)!=2 or any(len(r)!=4 or not all(map(math.isfinite,r)) for r in rows):
        raise ValueError("Missing wave return probes")
    (start,x,y,heading),(end,a,b,last) = rows
    dx,dy = a-x,b-y
    angle = math.radians(heading)
    along = dx*math.cos(angle)+dy*math.sin(angle)
    across = dx*math.sin(angle)-dy*math.cos(angle)
    if (start!=0 or end!=38 or x*(1 if moon else -1)<1260 or abs(last-heading)>1 or
            along<510 or abs(across)>15):
        raise ValueError(f"Blocked or deflected wave return {rows}")
    return dict(forwardCm=along,lateralCm=across)


def check_round(text, moon):
    rows = [tuple(map(float,line.split())) for line in re.findall(r"Court result ([^\r\n]+)",text)]
    if (len(rows)!=4 or [r[0] for r in rows]!=[1,360,365,395] or
            any(len(r)!=16 or not all(map(math.isfinite,r)) or r[1]!=int(moon)
                or r[13:15]!=(1,1) for r in rows)):
        raise ValueError(f"Missing result checkpoints or pointer release {rows}")
    first, held, reset, live = rows
    if (first[1:]!=held[1:] or first[2] not in (0,1) or first[5:8]!=(1,1,1)
            or first[3+int(first[2])]!=100 or not 0<=first[4-int(first[2])]<100
            or min(first[8:10])<=0 or min(first[10:12])<0):
        raise ValueError(f"Unstable result or missing personal stats {first} {held}")
    if (reset[2:13]!=(-1,0,0,0,0,0,0,0,0,0,10) or reset[-1]!=0 or
            live[2:12]!=(-1,0,0,0,0,0,0,0,0,0) or live[-1]<=0):
        raise ValueError(f"Incomplete restart {reset} {live}")
    return dict(winner=int(first[2]),sun=first[3],moon=first[4],point=first[8],
                damage=first[9],finalBlows=int(first[10]),defeats=int(first[11]))


def check_lineup(text):
    """Compare joint anchors relative to each model origin in centimetres."""
    rows = [tuple(map(float,row.split())) for row in re.findall(r"Court lineup ([^\r\n]+)",text)]
    if sorted(row[:2] for row in rows)!=[(f,s) for f in (75,150,290) for s in (0,1)]:
        raise ValueError(f"Missing front, side or rear lineup {rows}")
    gaps = []
    for tank, support in zip(sorted(rows)[::2], sorted(rows)[1::2]):
        for _,_,head,hip,left,right,knee_l,knee_r in (tank,support):
            if not (125<head<195 and 70<hip<120 and 0<min(left,right)<22 and max(left,right)<36
                    and left+15<knee_l<hip-12 and right+15<knee_r<hip-12):
                raise ValueError(f"Unexpected lineup anchors {rows}")
        gaps.append(round(tank[2]-support[2],2))
    if min(gaps)<5:
        raise ValueError(f"Check hero height difference {rows}")
    return {"headJointGapCm":gaps,"anchors":rows}


def check_hero_menu(text):
    rows = [tuple(map(int,row.split())) for row in re.findall(r"Court pick ([^\r\n]+)",text)]
    opening = rows[0][6:8] if rows else ()
    expected = [(45,1,0,0,0,320,*opening,1,1),(75,1,1,0,0,320,*opening,1,1),
                (150,1,1,1,4,180,10,2,1,0),(240,1,0,1,4,180,10,2,1,1),
                (285,1,0,0,0,320,10,2,1,0),(300,1,0,0,0,320,10,2,1,1)]
    phases=[("pick",75,150),("pick",240,285)]
    if "Court fan pick" in text:
        picks=[tuple(map(int,row.split())) for row in re.findall(r"Court fan pick ([^\r\n]+)",text)]
        if picks!=[(170,3,4,0,180,1),(200,3,3,1,215,0)] or "Cass first person fan 5" not in text:
            raise ValueError(f"Unexpected Cass selection {picks}")
        expected[3]=(240,1,0,0,3,215,10,2,1,1)
        phases.append(("fan pick",170,200))
    if opening not in ((1,0),(10,2)) or rows!=expected:
        raise ValueError(f"Unexpected hero selection or roster {rows}")
    for label,start,end in phases:
        phase = text.split(f"Court {label} {start} ",1)[1].split(f"Court {label} {end} ",1)[0]
        if sorted(re.findall(r"Court Sera seat (\d+) (\d+)",phase))!=[("0","4"),("1","4")]:
            raise ValueError("Expected one Sera on each side after switching")
        if "Court Cass seat" in text and sorted(re.findall(r"Court Cass seat (\d+) (\d+)",phase))!=[("0","3"),("1","3")]:
            raise ValueError("Expected one Cass on each side after switching")
    if "Ensure condition failed" in text or "Sera first person prism ready" not in text or "Vael first person equipment ready" not in text:
        raise ValueError("Check hero swap errors and first person equipment")
    return len(rows)


def check_controls(text):
    rows = [tuple(map(int,row.split())) for row in re.findall(r"Court controls ([^\r\n]+)",text)]
    expected = [(45,1,1,0,12,96,0,1,1),(75,1,1,2,13,98,1,1,1),
                (150,0,0,2,13,98,1,1,1),(225,1,1,2,13,98,1,1,1),
                (300,1,1,2,12,96,0,1,1)]
    if rows!=expected:
        raise ValueError(f"Unexpected menu, pause, aim or cursor state {rows}")
    return len(rows)


def plant_motion(text):
    """Paired world-space ankle displacement at the same pre-correction height."""
    rows = re.findall(r"Court plant ([^\r\n]+)",text)
    previous = {}
    low, lifted = [], []
    peak = vertical = tilt = 0.
    for line in rows:
        values = tuple(map(float,line.split()))
        frame, foot, z, x, y, a, b, dz, width, angle = values
        delta = math.hypot(a-x,b-y)
        if (not all(map(math.isfinite,values)) or not frame.is_integer() or frame<=0 or
                foot not in (0,1) or delta>9.01 or abs(dz)>.1 or width<8 or not 0<=angle<.01):
            raise ValueError("Invalid foot pose or excessive adjustment")
        if foot in previous:
            last,_,h,u,v,c,d,*_ = previous[foot]
            if frame<=last:
                raise ValueError("Duplicate or reversed ankle clock")
            if frame==last+1:
                group = low if max(z,h)<=14 else lifted
                group.append((math.hypot(x-u,y-v),math.hypot(a-c,b-d)))
        peak,vertical,tilt = max(peak,delta),max(vertical,abs(dz)),max(tilt,angle)
        previous[foot] = values
    if len(previous)!=2 or len(low)<50 or len(lifted)<50:
        raise ValueError("Insufficient low and raised ankle intervals")
    def describe(pairs):
        def summary(samples):
            return dict(mean=sum(samples)/len(samples),p95=sorted(samples)[math.ceil(.95*len(samples))-1],
                        max=max(samples))
        before,after = zip(*pairs)
        return dict(count=len(pairs),before=summary(before),after=summary(after))
    return dict(samples=len(rows),maxShiftCm=peak,maxVerticalCm=vertical,maxTiltRad=tilt,
                low=describe(low),other=describe(lifted))


def check_plant(motion):
    low = motion["low"]
    if low["after"]["mean"]>=low["before"]["mean"]:
        raise ValueError("No reduction in near-floor travel")
    if motion["other"]["after"]["max"]>=30:
        raise ValueError("Abrupt recovery in the 30 FPS shuttle")


def check_steps(text):
    """Compare evaluated ankles to their pre-IK position in the isolated shuttle."""
    rows = re.findall(r"Court step ([^\r\n]+)",text)
    bins = {"back":[],"left":[],"right":[]}
    height = tilt = 0.
    for line in rows:
        sample = tuple(map(float,line.split()))
        f,r,reach,after,shift,width,dz,angle = sample
        if (not all(map(math.isfinite,sample)) or math.hypot(f,r)>1.001 or
                width<8 or abs(dz)>1 or not 0<=angle<.02):
            raise ValueError("Invalid ankle separation, height, heading or rotation")
        height,tilt = max(height,abs(dz)),max(tilt,angle)
        if f<-.98:
            if abs(after-f*reach)>1:
                raise ValueError("Backpedal did not reverse the step")
            bins["back"].append(after)
        elif abs(r)>.98:
            if abs(after-f*reach)>1 or (abs(shift)>1 and shift*reach*r<0):
                raise ValueError("Incorrect lateral step")
            bins["right" if r>0 else "left"].append(shift)
    if any(len(b)<50 or min(b)>-5 or max(b)<5 for b in bins.values()):
        raise ValueError("Incomplete directional coverage")
    return dict(samples=len(rows),coverage={k:len(b) for k,b in bins.items()},
                maxHeightDeltaCm=height,maxAngleRad=tilt)


def check_stride(text):
    rows = re.findall(r"Court stride ([^\r\n]+)",text)
    times = set()
    turns = 0
    for line in rows:
        joints, phase, angle = map(float,line.split())
        if joints!=7 or not 0<=phase<=1.2 or not 0<=angle<=math.pi+.00001:
            raise ValueError("Invalid lower body sample")
        times.add(round(phase,2))
        turns += angle>.15
    if len(times)<8 or turns<10:
        raise ValueError("Missing independent lower body movement")
    return dict(samples=len(rows),distinctTimes=len(times),changed=turns)


def check_face(text):
    rows = re.findall(r"Court face ([^\r\n]+)",text)
    blinks = hits = blends = open_eyes = 0
    for index,row in enumerate(rows):
        blink,hit,rest,gap,alpha = map(float,row.split())
        if not (0<=blink<=1 and 0<=hit<=1 and 0<=alpha<=1 and math.isfinite(rest) and rest>0 and 0<=gap<=rest*1.001):
            raise ValueError("Invalid evaluated facial pose")
        ratio = gap/rest
        # The trace is rounded to four decimal places. Tension varies from
        # zero to one. Its contribution to closing the lids is at most .14.
        minimum = 1-.91*max(blink,.62*hit+.14)
        maximum = 1-.91*max(blink,.62*hit)
        if not minimum-.015 <= ratio <= maximum+.015:
            raise ValueError("Lid positions do not match expression")
        blinks += blink>.9 and ratio<.2
        hits += hit>.65 and blink==0 and ratio<.65
        # Exclude the initial clip assignment for all ten pawns at 30 FPS.
        blends += index>=30 and 0<alpha<1
        open_eyes += blink==0 and hit==0 and ratio>.98
    if len(rows)<320 or min(blinks,hits,blends,open_eyes)<1:
        raise ValueError("Missing blink, impact, transition or rest expression")
    return dict(samples=len(rows),blink=blinks,impact=hits,transition=blends,open=open_eyes)


def check_livery(text, moon):
    for side in (0, 1):
        viewer = int(moon)
        for rival in (0, 1):
            count = text.count(f"Vael livery viewer={viewer} side={side} rival={rival}")
            if count != (5 if rival == (side != viewer) else 0):
                raise ValueError(f"Unexpected livery count for {viewer=} {side=} {rival=} {count=}")


def check_support_kit(text,player):
    def events(name):
        return [tuple(map(float,r.split())) for r in re.findall(rf"Court {name} {player} ([^\r\n]+)",text)]
    casts=events("support cast")
    if [r[0] for r in casts]!=[1,2,3] or casts[-1][2]!=0 or not 5.7<casts[-1][1]<6.1:
        raise ValueError(f"Unexpected Sera cast order, charge or timing {casts}")
    if any(text.count(f"Court cue {cue} local 1")!=1 for cue in (17,18)):
        raise ValueError("Missing or duplicate Grace or Daybreak cue")
    grace=events("grace")
    if len({r[0] for r in grace})!=len(grace) or any(
            lane not in range(5) or not 0<=gain<=38 or not 0<=distance<=400 for lane,gain,distance in grace):
        raise ValueError("Bad Grace burst")
    start=casts[-1][1]+.5
    cleanse=events("cleanse")
    if (len(cleanse)!=1 or cleanse[0][0]!=4 or cleanse[0][2]!=0 or
            not start<=cleanse[0][1]<=start+.034):
        raise ValueError(f"Expected a cleanse after the warning {cleanse}")
    totals=Counter()
    elapsed=Counter()
    for lane,now,gain,distance,dt in events("daybreak"):
        if (lane not in range(5) or not start-.0001<=now<=start+3.034 or
                not 0<dt<=.03334 or not 0<=distance<=600 or not 0<=gain<=30*dt+.001):
            raise ValueError("Bad Daybreak tick")
        totals[lane]+=gain
        elapsed[lane]+=dt
    burst=sum(g for lane,g,_ in grace if lane!=4)
    if (burst<=0 or sum(v for lane,v in totals.items() if lane!=4)<=0 or
            abs(elapsed[4]-3)>.002 or max(elapsed.values())>3.002):
        raise ValueError(f"Incomplete allied recovery {burst=} {totals=} {elapsed=}")
    return dict(graceAllies=burst,daybreak=dict(totals),duration=elapsed[4])


def check_fan_arm(text):
    poses=[tuple(map(float,row.split())) for row in re.findall(r"Court fan arm ([^\r\n]+)",text)]
    if (len(poses)<12 or any(not (0<=cut<=1 and 0<=snap<=1) for cut,snap in poses)
            or not any(snap>cut+.3 for cut,snap in poses)
            or not any(cut>.98 for cut,snap in poses)
            or not any(snap<.1 and cut>snap+.05 for cut,snap in poses)):
        raise ValueError(f"Incomplete third-person fan motion in {len(poses)} poses")
    return len(poses)


def check_play_cass(text,player):
    def rows(name):
        return [tuple(map(float,r.split())) for r in re.findall(rf"Court {name} ([^\r\n]+)",text)]
    owner=rows("fan owner")
    if ([r[0] for r in owner]!=list(range(1,321)) or owner[0][3]!=215 or
            any(r[1]!=player for r in owner) or text.count("Cass first person fan 5")!=1 or
            text.count("Cass carried fan 5")!=2 or
            "Vael first person equipment ready" in text or "Sera first person prism ready" in text):
        raise ValueError(f"Incorrect Cass player or equipment, {len(owner)} samples")
    casts=[(slot,now) for team,slot,now in rows("Cass cast") if team==player]
    if [slot for slot,_ in casts]!=[1,2,3] or any(abs(now*30-frame)>1.01 for (_,now),frame in zip(casts,(65,109,128))):
        raise ValueError(f"Unexpected Cass casts {casts}")
    poses=rows("fan pose")
    if not poses or poses[0][1]!=13 or max(r[1] for r in poses)<25 or max(r[2] for r in poses)<.9:
        raise ValueError("Missing Cass windup or opening")
    if any(text.count(f"Court cue {cue} local 1")!=1 for cue in (20,21,22)) or "Court cue 19 local 1" not in text:
        raise ValueError("Missing or duplicate Cass cues")
    hits=rows(f"fan {player}")
    start=casts[-1][1]+.5
    if not any(r[3] for r in hits) or any(bool(r[3])!=(start<=r[0]<start+4) for r in hits if abs(r[0]-start)>.001 and abs(r[0]-start-4)>.001):
        raise ValueError("Check Crucible warning or full fan contacts")
    return dict(casts=casts,contacts=len(hits),full=sum(r[3] for r in hits),temper=sum(r[5] for r in hits))


def check_cass(text):
    if sorted(re.findall(r"Court Cass seat (\d+) (\d+)",text))!=[("0","3"),("1","3")]:
        raise ValueError("Expected one Cass per team")
    groups={}
    pressure={}
    summary=Counter()
    for row in re.findall(r"Court fan (\d+ [^\r\n]+)",text):
        team,now,lane,rank,full,damage,gain,distance,expiry=map(float,row.split())
        if (team not in (0,1) or lane not in range(5) or full not in (0,1) or
                rank not in range(5 if full else 2) or not 0<distance<=460.001 or
                not 0<damage<=(35 if full or rank==0 else 17.5) or not 0<=gain<=damage*.3+.001 or
                not abs(expiry-now-1.25)<.001):
            raise ValueError(f"Invalid Cass contact {row}")
        groups.setdefault((team,now),[]).append((rank,distance,lane))
        pressure.setdefault((1-team,lane),[]).append((now,expiry))
        summary["contacts",int(team)]+=1
        if rank: summary["secondary"]+=1
        if distance>310: summary["outsideSweep"]+=1
        summary["temper"]+=gain
    for row in re.findall(r"Court reduced mend ([^\r\n]+)",text):
        team,lane,now,before,after,maximum=map(float,row.split())
        if not any(begin<=now<=end for begin,end in pressure.get((team,lane),())):
            raise ValueError("Mend reduction without a recent enemy fan hit")
        base=36.8 if before<maximum*.4 else 32
        if abs(after-min(maximum,before+.7*base))>.002:
            raise ValueError("Incorrect pressure reduction")
        if after<maximum: summary["uncappedReducedHeals"]+=1
    for group in groups.values():
        order=sorted(group)
        if ([rank for rank,_,_ in order]!=list(range(len(group))) or
                len({lane for _,_,lane in group})!=len(group) or
                any(a[1]>b[1]+.001 for a,b in zip(order,order[1:]))):
            raise ValueError("Fan order or duplicate target")
    if not all(summary["contacts",team] for team in range(2)) or not summary["outsideSweep"]:
        raise ValueError(f"Missing fan coverage {summary}")
    return summary


def check_sera(text,player=None,brawl=False):
    if sorted(re.findall(r"Court Sera seat (\d+) (\d+)",text))!=[("0","4"),("1","4")]:
        raise ValueError("Missing Sera seats")
    counts=Counter()
    reduced=set()
    if brawl:
        for row in re.findall(r"Court reduced mend ([^\r\n]+)",text):
            team,lane,t,before,after,maximum=map(float,row.split())
            reduced.add((team,lane,t))
    last={}
    for row in re.findall(r"Court pulse ([^\r\n]+)",text):
        t,team,other,lane,before,after,maximum,distance=map(float,row.split())
        if (team not in (0,1) or other not in (0,1) or lane not in range(5) or
                not 0<distance<=2200 or not 0<before<=maximum or not 0<=after<=maximum or
                maximum!=(180 if lane==4 else 215 if brawl and lane==3 else 320) or not 0<=t<math.inf or t-last.get(team,-1)<.2399):
            raise ValueError("Invalid Sera pulse")
        last[team]=t
        if team==other:
            factor=.7 if (team,lane,t) in reduced else 1
            expected=min(maximum,before+factor*(36.8 if before<maximum*.4 else 32))
            if factor<1: counts["pressured",int(team)]+=1
            if team==player and before==after==maximum and lane!=4:
                counts["full",int(team)]+=1
                continue
            if lane==4 or before>=maximum or abs(after-expected)>.003:
                raise ValueError("Bad Sera recovery")
            counts["heal",int(team)]+=1
        else:
            if min(abs(after-max(0,before-n)) for n in (17,4.25,9.35))>.003:
                raise ValueError("Bad Sera hit")
            counts["hit",int(team)]+=1
    for row in re.findall(r"Court sanctuary ([^\r\n]+)",text):
        team,lane,gain,distance=map(float,row.split())
        if team not in (0,1) or lane not in range(5) or not 0<=gain<=.768 or not 0<=distance<=400:
            raise ValueError("Bad Sanctuary recovery")
        counts["field",int(team)]+=gain
    if player is not None:
        if text.count("Sera first person prism ready")!=1 or "Vael first person equipment ready" in text:
            raise ValueError("Wrong owner equipment")
        if not all(f"Court cue {i} local 1" in text for i in (14,15,16)) or text.count("Court cue 16 local 1")!=1:
            raise ValueError("Missing player cast audio or duplicate Sanctuary")
    if any(counts[k,side]<=0 for k in ("heal","hit","field") for side in ((player,) if player is not None else (0,1))):
        raise ValueError(f"Incomplete Sera coverage {counts}")
    return counts


def decision_timing(text,hz,sliding=False,support=False,play_sera=False):
    """Measure scheduled decisions per active life, excluding respawn waits."""
    lives = {}
    elapsed = []
    drift = []
    for row in re.findall(r"Drill decision ([^\r\n]+)",text):
        side,lane,stamp,first,old = row.split()
        key = int(side),int(lane)
        t = float(stamp)
        if (key[0] not in (0,1) or not 0<=key[1]<5 or not 0<=t<math.inf
                or first not in ("0","1") or int(old)!=int(sliding)):
            raise ValueError("Invalid decision identity or clock")
        if first=="1":
            if key in lives and t<=lives[key][1]:
                raise ValueError("Nonmonotonic decision reset")
            lives[key] = t,t,0
            continue
        if key not in lives:
            raise ValueError("Missing first decision")
        start,previous,n = lives[key]
        if t<=previous:
            raise ValueError("Repeated decision")
        elapsed.append(t-previous)
        drift.append(t-start-.1*(n+1))
        lives[key] = start,t,n+1
    if len(lives)!=(8 if play_sera else 7 if support else 9) or (support and any(lane==4 for _,lane in lives)) or len(elapsed)<90:
        raise ValueError("Incomplete decision coverage")
    if not sliding and (min(drift)<-.0002 or max(drift)>1/hz+.0002):
        raise ValueError(f"Decision drift outside one step: {min(drift)}, {max(drift)}")
    return dict(bots=len(lives),intervals=len(elapsed),effectiveHz=len(elapsed)/sum(elapsed),
                maxDriftMs=1000*max(drift),longestMs=1000*max(elapsed))


def guard_contests(text,straight=False):
    """Count actual Veil contacts separately from opportunities to circle."""
    steps = []
    for row in re.findall(r"Guard step ([^\r\n]+)",text):
        time,team,lane,target,distance,enabled = row.split()
        if (int(team) not in (0,1) or int(lane) not in (3,4) or not 0<=int(target)<5
                or not 0<float(distance)<=330 or int(enabled)!=int(not straight) or not 0<=float(time)<math.inf):
            raise ValueError("Bad guard approach")
        steps.append((float(time),team,lane,target))
    outcomes = Counter()
    for row in re.findall(r"Guard contest ([^\r\n]+)",text):
        time,team,lane,target,kind,loss = row.split()
        kind = int(kind)
        if (int(team) not in (0,1) or not 0<=int(lane)<5 or not 0<=int(target)<5 or
                kind not in (2,4,8) or not 0<float(loss)<={2:9.75,4:21.45,8:39}[kind] or not 0<=float(time)<math.inf):
            raise ValueError("Bad guard outcome")
        outcomes[{2:"front",4:"dawn",8:"flank"}[kind]] += 1
        if kind==8 and any(0<=float(time)-at<=1.5 and (t,a,b)==(team,lane,target)
                           for at,t,a,b in steps):
            outcomes["flankAfterOpportunity"] += 1
    return dict(opportunities=len(steps),front=outcomes["front"],dawn=outcomes["dawn"],
                flank=outcomes["flank"],flankAfterOpportunity=outcomes["flankAfterOpportunity"])


def check_weave(text):
    rows = [tuple(map(float,line.split())) for line in re.findall(r"Court weave ([^\r\n]+)",text)]
    if len(rows)!=320:
        raise ValueError("Expected 320 turning samples")
    turns = {-1:0,1:0}
    movement = {-1:0,1:0}
    delays = []
    pending = None
    for i,(frame,side,yaw,speed,hp,pitch) in enumerate(rows):
        beat = (frame-108)%48
        requested = (1 if beat<12 or beat>=36 else -1) if 108<=frame<252 and hp>0 else 0
        if frame!=i+1 or not all(map(math.isfinite,rows[i])) or side!=requested or not 0<=hp<=320:
            raise ValueError("Invalid turning sample")
        if not side:
            pending = None
            continue
        if side!=rows[i-1][1]:
            pending = frame
        delta = (rows[i+1][2]-yaw+180)%360-180
        vertical = rows[i+1][5]-pitch
        if rows[i+1][4]>0 and (abs(delta+side*2.88)>.01 or abs(vertical-side*.36)>.01):
            raise ValueError(f"Unexpected default look gain at {frame}: {delta=} {vertical=}")
        turns[int(side)] += 1
        if side*speed>100:
            movement[int(side)] += 1
            if pending is not None:
                delays.append(int(frame-pending))
                pending = None
    if min(turns.values())<30 or min(movement.values())<15 or len(delays)<3:
        raise ValueError("Missing measured turns or lateral reversals")
    return dict(turnFrames=sum(turns.values()), turnDirections=turns, lateralFrames=movement, framesTo100cmPerSec=delays)


def approach_stats(text, moon, samples=320):
    rows = []
    for line in text.splitlines():
        if "Court approach " not in line:
            continue
        values = tuple(map(float,line.split("Court approach ",1)[1].split()))
        frame, side, x, y, hp, ally, rival, front, close = values
        if (not all(map(math.isfinite,values)) or frame != len(rows)+1 or side != int(moon)
                or not 0 <= hp <= 320 or min(ally,rival,front)<0 or not 0<=close<=9
                or (front != 150 and (front < 150) != bool(close))):
            raise ValueError("Invalid approach trace")
        rows.append(values)
    if len(rows)!=samples:
        raise ValueError(f"Expected {samples} approach samples")
    alive = [r for r in rows if r[4]>0]
    if not alive:
        raise ValueError('No live frames')
    def first(test):
        return next((r[0] for r in alive if test(r)),None)
    # Front counts both teams. An empty sector proves no close pawn ahead,
    # but an occupied one cannot establish an enemy is in the attack cone.
    close_frames = empty_front = longest = streak = 0
    anchor = None
    for row in rows:
        if row[4]<=0 or row[6]>310:
            anchor = None
            continue
        close_frames += 1
        empty_front += row[7]>310
        if anchor is None or abs(anchor-row[6])>1:
            anchor, streak = row[6], 0
        streak += 1
        longest = max(longest, streak)
    return dict(rivalInReachFrames=close_frames, emptyFrontWithRivalFrames=empty_front,
                longestStableRivalRangeFrames=longest,
                alive=len(alive),pointFrame=first(lambda r: math.hypot(r[2],r[3])<POINT_RADIUS_CM),
                reachFrame=first(lambda r: r[6]<=310),damageFrame=first(lambda r:r[4]<320),
                nearestRivalCm=min(r[6] for r in alive),nearestFrontCm=min(r[7] for r in alive),
                frontUnder150=sum(bool(r[8]) for r in alive),frontUnder120=sum(r[7]<120 for r in alive),
                groupedFront=sum(r[8]>=2 for r in alive),rivalUnder150=sum(r[6]<150 for r in alive),
                endHealth=rows[-1][4],endX=rows[-1][2])


def audio_stats(samples, frames):
    if len(samples) != frames*2 or not all(map(math.isfinite, samples)):
        raise ValueError("Incomplete or invalid stereo recording")
    peak = max(map(abs, samples))
    rms = math.sqrt(sum(x*x for x in samples)/len(samples))
    side = math.sqrt(sum((l-r)**2 for l,r in zip(samples[::2],samples[1::2]))/frames)
    if peak >= 1 or rms < .001 or side < .0001:
        raise ValueError(f"Clipping, silence or mono recording {peak=} {rms=} {side=}")
    return peak, rms, side


def observed_sweeps(text):
    totals = [0,0]
    for line in re.findall(r"Observed sweep ([^\r\n]+)",text):
        side,age,distance = line.split()
        if (side not in ("0","1") or not 0<=float(age)<=.14 or
                not (150 if side=="1" else 310)<=float(distance)<=1200):
            raise ValueError("Invalid observer sweep")
        totals[int(side)] += 1
    return totals


def verify_movie(movie, expected):
    decoded = subprocess.check_output([
        "ffprobe","-v","error","-select_streams","v:0","-count_frames",
        "-show_entries","stream=nb_read_frames","-of","csv=p=0",movie],
        stderr=subprocess.STDOUT,text=True).strip()
    if decoded!=str(expected):
        raise ValueError(f"Expected {expected} decoded video frames, got {decoded}")


def encode_fight(screens, inputs, movie):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-xerror", "-n", "-threads", "1", "-framerate", "30",
                    "-i", screens / "MovieFrame%05d.png", *inputs, "-pix_fmt", "yuv420p",
                    "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", movie], check=True)
    verify_movie(movie,320)


def check_defense_panel(screens):
    # Native 720p, before video compression. Check the dark plate, accent
    # and visible lettering separately. Wording still needs visual review.
    colors = {142:(255,212,129),192:(255,118,85),242:(93,235,255)}
    for n,tint in colors.items():
        raw = subprocess.check_output(["ffmpeg","-loglevel","error","-i",screens/f"MovieFrame{n:05}.png",
                                       "-vf","crop=165:23:22:608","-f","rawvideo","-pix_fmt","rgb24","-"])
        pixels = list(zip(raw[::3],raw[1::3],raw[2::3]))
        dark = sum(max(pixel)<90 for pixel in pixels)
        accent = sum(max(abs(a-b) for a,b in zip(pixels[i*165+1],tint))<20 for i in range(23))
        letters = sum(max(pixel)>135 for i,pixel in enumerate(pixels) if 32<=i%165<156)
        if dark<2800 or accent<19 or letters<45:
            raise ValueError(f"Defender banner missing or wrong tint at {n}: {dark}, {accent}, {letters}")


def check_crossfire_arcs(screens):
    # At 720p in this pose the earlier impact is at lower left and
    # the frontal block sits directly above the reticle.
    for frame in (192,207):
        raw = subprocess.check_output(["ffmpeg","-loglevel","error","-i",screens/f"MovieFrame{frame:05}.png",
                                       "-vf","crop=260:260:510:230","-pix_fmt","rgb24","-f","rawvideo","-"])
        red = gold = 0
        for i,(r,g,b) in enumerate(zip(raw[::3],raw[1::3],raw[2::3])):
            x,y = i%260+510,i//260+230
            if 535<x<595 and 350<y<445 and r>245 and abs(g-66)<10 and abs(b-33)<10:
                red += 1
            if 590<x<710 and 240<y<305 and r>245 and abs(g-215)<10 and abs(b-101)<10:
                gold += 1
        if gold<120 or (red<120 if frame==192 else red>40):
            raise ValueError(f"Unexpected crossfire arcs at {frame}, red {red}, gold {gold}")


def crossfire_results(text):
    rows = re.findall(r"Defense followup ([^\r\n]+)",text)
    if len(rows)!=1 or tuple(map(float,rows[0].split()))!=(6,8,11,2,9.75,.1,1):
        raise ValueError(f"Expected a frontal Veil reduction 100 ms after the flank, got {rows}")
    return defense_results(text)


def defense_results(text):
    rows = [tuple(map(float,s.split())) for s in re.findall(r"Defense contact ([^\r\n]+)",text)]
    if len(rows)!=6:
        raise ValueError(f"Expected six late presses, got {len(rows)}")
    for row,frame,flags,loss in zip(rows,range(35,320,50),(0,0,2,8,4,1),(0,0,9.75,39,21.45,39)):
        expected = (frame,int(frame!=35),int(frame!=85),316,302,flags,flags,loss,1)
        if row!=expected:
            raise ValueError(f"Late press at frame {frame} expected {expected}, got {row}")
    return [r[7] for r in rows]


def check_veil_pixels(screens):
    # Fixed 720p east pillar view. Require a wide crimson band so
    # isolated armor highlights and gold contact effects cannot pass.
    widths = []
    for n in (35,79,107,131):
        raw = subprocess.check_output(["ffmpeg","-loglevel","error","-i",screens/f"MovieFrame{n:05}.png",
                                       "-vf","crop=180:60:470:390","-pix_fmt","rgb24","-f","rawvideo","-"])
        if len(raw)!=180*60*3:
            raise ValueError(f"Invalid Veil image region at frame {n}")
        widths.append(len({i%180 for i,(r,g,b) in enumerate(zip(raw[::3],raw[1::3],raw[2::3]))
                           if r>=205 and b>=60 and b>g+12 and r>b+35}))
    if max(widths[0],widths[3])>40 or min(widths[1:3])<120:
        raise ValueError(f"Unexpected guard light through cover, front or flank: {widths}")
    return widths


def veil_boundary(text):
    rows = [tuple(map(int,row.split())) for row in re.findall(r"Veil boundary ([^\r\n]+)",text)]
    if len(rows)!=311:
        raise ValueError(f"Expected 311 Veil boundary samples, got {len(rows)}")
    visible = []
    for n,(frame,active,front,clear,shown) in enumerate(rows,10):
        if (n!=frame or any(v not in (0,1) for v in (active,front,clear,shown))
                or active!=int(20<=n<160) or shown!=active*front*clear):
            raise ValueError(f"Veil boundary mismatch at {n}")
        if shown:
            visible.append(n)
    if not visible or visible!=list(range(visible[0],visible[-1]+1)) or not (
            50<visible[0]<=70 and 100<visible[-1]<120):
        raise ValueError(f"Unexpected guard visibility window {visible[:2]} to {visible[-2:]}")
    return visible[0],visible[-1]


def corner_results(text):
    rows = [tuple(map(float,s.split())) for s in re.findall(r"Corner contact ([^\r\n]+)",text)]
    focus = list(map(int,re.findall(r"Corner focus ([01])\b",text)))
    if len(rows)!=6 or len(focus)!=320:
        raise ValueError(f"Incomplete corner probe {len(rows)} contacts, {len(focus)} focus frames")
    for row,frame,flags,loss in zip(rows,range(35,320,50),(0,2,8,4,1,0),(0,9.75,39,21.45,39,0)):
        when,count,kind,damage,distance,swung,health = row
        if (when!=frame or count!=int(loss>0) or kind!=flags or damage!=loss or swung!=1 or health!=320 or
                not 250<distance<310 or focus[frame-1]!=int(loss>0)):
            raise ValueError(f"Corner response disagrees at {frame}, {row}, focus {focus[frame-1]}")
    if any(focus[20:50]+focus[270:]) or not all(focus[72:246]):
        raise ValueError("Unstable focus or target marked through the pillar")
    return [r[3] for r in rows]


def sweep_events(text):
    events = []
    for line in re.findall(r"Sweep arc ([^\r\n]+)",text):
        now,swing,hit,count = map(float,line.split())
        if (not .0349<=now-swing<=.2401 or swing<0 or
                (events and swing<=events[-1][0]) or count not in range(7) or hit!=int(count>0)):
            raise ValueError("Invalid sweep timing or confirmation")
        events.append((swing,int(hit)))
    return events


def interrupted_contact(text):
    """Count only a final confirmed hit immediately followed by defeat before arc onset."""
    tail = text.rsplit("Sweep arc ",1)[-1]
    cues = re.findall(r"\[\s*(\d+)\]LogTemp: Display: Court cue (2|6|8|12) local 1",tail)
    if len(cues)!=3:
        return 0
    (t,swing),(hit,confirm),(end,down) = cues
    if swing!="2" or confirm not in ("6","12") or down!="8" or t!=hit or int(end)-int(t) not in (1,2):
        return 0
    health = {int(f):float(hp) for f,hp in re.findall(
        r"\[\s*(\d+)\]LogTemp: Display: Court approach \d+ [01] \S+ \S+ (\S+)",tail)}
    if int(end)==int(t)+2:
        # At 30 Hz the first visual opportunity is two frames after contact
        # (35 ms minimum). Require proof of the intermediate live frame.
        if not re.search(r"LogInit: Command Line: [^\r\n]*-BENCHMARK -FPS=30(?:\s|$)",text):
            return 0
        if health.get(int(t)+1,0)<=0 or not re.search(
                rf"\[\s*{int(t)}\]LogTemp: Display: Court owner swing [1-5]\b",tail):
            return 0
    return int(health.get(int(t),0)>0 and health.get(int(end))==0)


def interrupted_miss(text):
    """Match a confirmed zero-target swing that ended in defeat before its arc."""
    tail=text.rsplit("Sweep arc ",1)[-1]
    events=re.findall(r"\[\s*(\d+)\]LogTemp: Display: Court (owner swing \d+|cue (?:2|6|8|12) local 1)",tail)
    if [kind for _,kind in events]!=["owner swing 0","cue 2 local 1","cue 8 local 1"]:
        return 0
    attack,sound,down=[int(frame) for frame,_ in events]
    health={int(frame):float(hp) for frame,hp in re.findall(
        r"\[\s*(\d+)\]LogTemp: Display: Court approach \d+ [01] \S+ \S+ (\S+)",tail)}
    return int(attack==sound and down==attack+1 and health.get(sound,0)>0 and health.get(down)==0)


def check_mix(raw, text, fight):
    if "Court stereo mix complete" not in text:
        raise ValueError("Missing audio capture marker")
    local = Counter(map(int, re.findall(r"Court cue (\d+) local 1", text)))
    remote = Counter(map(int, re.findall(r"Court cue (\d+) local 0", text)))
    print("Local cues", local, "remote cues", remote)
    if not remote[2] or (fight and not all(local[k] for k in (0,2,3,4))):
        raise ValueError("Missing remote sweep or local fight cues")
    if fight and "Observed sweep " in text:
        ally,rival = observed_sweeps(text)
        print("Observer sweep triggers",dict(ally=ally,rival=rival))
    if fight and "Sweep arc " in text:
        events = sweep_events(text)
        cancelled = interrupted_contact(text)
        if cancelled:
            print("Final confirmed contact interrupted by defeat before arc onset")
        miss=interrupted_miss(text)
        if miss:
            print("Final zero-target swing interrupted by defeat before arc onset")
        if len(events)+cancelled+miss!=local[2] or sum(hit for _,hit in events)+cancelled!=local[6]+local[12] or remote[12]:
            raise ValueError("Local arc and audio totals disagree")
        print("Sweep visual triggers",events)
    samples = array.array("f", raw.read_bytes())
    print("Stereo peak, RMS, difference RMS", *audio_stats(samples, 320*1600))


def check_dawn(text):
    frames = re.findall(r"Dawn frame ([^\r\n]+)",text)
    if len(frames)!=320:
        raise ValueError("Missing Dawn capture frames")
    windup, active = [], []
    for index,line in enumerate(frames,1):
        number,left,guard,visible,hp = map(float,line.split())
        if number!=index or not all(map(math.isfinite,(left,guard,hp))) or not 0<=hp<=320:
            raise ValueError("Invalid Dawn frame")
        if visible not in (0,1) or (left>.0001 and not visible) or (left<-.0001 and visible):
            raise ValueError("Field visibility mismatch")
        if left>4.0001:
            windup.append(index)
            if guard>0:
                raise ValueError("Premature protection")
        elif left>.0001:
            if abs(left-guard)>.0001 and left<3.9999:
                raise ValueError("Missing protection")
            active.append(index)
        elif guard>.0001:
            raise ValueError("Stale protection")
    if not 14<=len(windup)<=16 or not 119<=len(active)<=121 or not 77<=windup[0]<=79:
        raise ValueError(f"Unexpected Dawn timing {len(windup)} / {len(active)}")
    if windup+active!=list(range(windup[0],active[-1]+1)):
        raise ValueError("Interrupted Dawn capture")
    guarded = 0
    for line in re.findall(r"Dawn damage ([^\r\n]+)",text):
        left,protect,veil,loss = map(float,line.split())
        if not all(map(math.isfinite,(left,loss))) or protect not in (0,1) or veil not in (0,1):
            raise ValueError("Invalid Dawn damage")
        if (0.0001<left<3.9999 and not protect) or ((left<-.0001 or left>4.0001) and protect):
            raise ValueError("Damage disagrees with phase")
        if protect and not veil:
            if abs(loss-21.45)>.01:
                raise ValueError("Unexpected guarded damage")
            guarded += 1
    if not guarded:
        raise ValueError("Missing guarded damage")
    return dict(warningFrames=len(windup),activeFrames=len(active),guardedHits=guarded)


def arrow_tilt(image, height):
    """Read cyan arrow geometry at the first return and before the scripted turn."""
    size = round(28*height/720)
    x = round(587*height/720)-size//2
    y = round(84*height/720)-size//2
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",image,"-frames:v","1",
            "-vf",f"crop={size}:{size}:{x}:{y}","-pix_fmt","rgb24","-f","rawvideo","-"])
    if len(raw)!=size*size*3:
        raise ValueError("Incomplete compass image")
    pixels = [(i%size,i//size) for i,(r,g,b) in enumerate(zip(raw[::3],raw[1::3],raw[2::3]))
              if b>190 and g>160 and g-r>80]
    if len(pixels)<30:
        raise ValueError("Missing route arrow")
    cx,cy = [sum(axis)/len(pixels) for axis in zip(*pixels)]
    tilt = -sum((u-cx)*(v-cy) for u,v in pixels)/max(1,sum((v-cy)**2 for _,v in pixels))
    return tilt


def counter_results(text):
    rows = [tuple(map(float, r.split())) for r in re.findall(r"Counter proof ([^\r\n]+)",text)]
    if [(phase,at) for phase,at,*_ in rows] != [(i,j) for i in range(3) for j in (48,56,88)]:
        raise ValueError(f"Incomplete counter capture {rows}")
    for phase,at,x,hp,rival,ready,point,score in rows:
        if hp!=310.25 or rival!=(320 if at==48 else 310.25 if phase==1 else 281):
            raise ValueError(f"Unexpected damage {rows}")
        if ready!=(at==48 or phase==0) or (at==48 and point!=1):
            raise ValueError(f"Unexpected guard or control {rows}")
        if phase!=2 or at==48:
            if abs(x-565)>.5 or point!=1:
                raise ValueError(f"Unwanted displacement {rows}")
    if abs(rows[-1][2]-725)>1 or rows[-1][6]!=2 or rows[-1][-1]<=rows[-3][-1]:
        raise ValueError(f"Push did not take the point {rows}")
    return rows[-1][2]-rows[-3][2], rows[-1][-1]-rows[-3][-1]


def escort_results(text):
    rows = [tuple(map(float,r.split())) for r in re.findall(r"Escort contact ([^\r\n]+)", text)]
    expected = [(35,39,39,0,0,2),(85,9.75,9.75,1,1,2),(135,9.75,39,0,0,2),
                (185,39,39,0,0,2),(235,39,39,0,0,2),(285,5,9.75,1,1,2)]
    if rows!=expected:
        raise ValueError(f"Unexpected front and rear guard outcomes {rows}")
    return [r[2] for r in rows]


def check_dawn_arc(text,support=False,play_sera=False,brawl=False):
    rows = re.findall(r"Dawn Arc attached owner (\d+) scale ([^\s]+)",text)
    if sorted(rows)!=[("0","1.000")]*(6 if brawl else 8 if support else 10)+([] if play_sera else [("1","0.480")]):
        raise ValueError("Dawn Arc attachment count or scale mismatch")


def check_sweep(screens, events, equipment=False):
    # Bright metallic trim biases the centroid. With equipment, isolate the
    # saturated emissive core while retaining the area, motion and decay gates.
    red_min = 255 if equipment else 249
    """First miss and first contact in the 30 Hz Sun fight, measured below the reticle."""
    if [hit for _,hit in events[:2]]!=[0,1]:
        raise ValueError("Expected a confirmed miss followed by contact")
    for swing,hit in events[:2]:
        start = round(swing*30)+1
        size = 940*215*3
        raw = subprocess.check_output([
            "ffmpeg","-v","error","-start_number",str(start),"-i",screens/"MovieFrame%05d.png",
            "-frames:v","9","-vf","crop=940:215:170:385","-pix_fmt","rgb24","-f","rawvideo","-"])
        if len(raw)!=size*9:
            raise ValueError("Missing arc frames")
        samples = []
        for n in range(9):
            pixels = raw[n*size:(n+1)*size]
            xs = [i%940 for i,(r,g,b) in enumerate(zip(pixels[::3],pixels[1::3],pixels[2::3]))
                  if ((r>=red_min and g>194 and g-b>55) if hit else (b>235 and g>190 and g-r>50))]
            samples.append((len(xs),sum(xs)//len(xs) if xs else -1))
        print("Gold" if hit else "Cyan",samples)
        # The brightest part can cross the right half on either frame.
        left = samples[5]
        if not any(min(right[0],left[0])>=550 and right[1]-left[1]>=350 and
                   max(samples[0][0],samples[-1][0])<=.5*max(right[0],left[0])
                   for right in samples[2:4]):
            raise ValueError("Expected a brief right-to-left sweep")


def capture_status(text):
    rows = [tuple(map(int,row.split())) for row in re.findall(r"Court capture status ([^\r\n]+)",text)]
    if len(rows)!=320 or any(len(r)!=4 or r[0]!=i or r[1] not in range(6) or
                              r[2] not in (0,1) or r[3] not in (0,1) for i,r in enumerate(rows,1)):
        raise ValueError("Invalid capture status frames")
    return rows


def sun_floor_regions(trace,first):
    """Select the ring location from the camera's logged spawn position."""
    center = (854,110,424,462)
    respawn = (114,42,670,398)
    samples = re.findall(r"Court approach ([^\r\n]+)",trace)
    if not samples:
        return [(center,first,320-first)]
    if len(samples)!=320:
        raise ValueError("Incomplete camera positions")
    segments = []
    for index,sample in enumerate(samples):
        frame,team,x,y,hp,*_ = map(float,sample.split())
        if frame!=index+1 or team!=0 or not math.isfinite(math.hypot(x,y)):
            raise ValueError("Invalid Sun camera position")
        if index<first:
            continue
        # The death recap has a cyan border across the center stripe.
        region = (408,110,870,462) if hp<=0 else center
        if hp>0 and abs(x+1580)<1 and abs(y-385)<1:
            region = respawn
        if segments and region==segments[-1][0]:
            segments[-1][2] += 1
        else:
            segments.append([region,index,1])
    return segments


def check_seal(screens, pair=False, sun=False, wide=False, trace=None):
    """Sun fight at 720p. After defeat the camera fixes the eastern diamond in view."""
    def colored_frames(rect,start,count):
        width,height,x,y = rect
        raw = subprocess.check_output([
            "ffmpeg","-v","error","-start_number",str(start),"-i",screens/"MovieFrame%05d.png",
            "-frames:v",str(count),"-vf",f"crop={width}:{height}:{x}:{y}",
            "-pix_fmt","rgb24","-f","rawvideo","-"])
        size = width*height*3
        if len(raw)!=size*count:
            raise ValueError("Incomplete transition capture")
        colored = []
        for n in range(count):
            pixels = raw[n*size:(n+1)*size]
            rgb = zip(pixels[0::3],pixels[1::3],pixels[2::3])
            amount = sum(b-r>80 and g-r>55 for r,g,b in rgb) if sun else sum(r-max(g,b)>65 for r,g,b in rgb)
            if amount>40:
                colored.append(n+start)
        return colored
    if sun and trace is not None:
        # The capture log records the authoritative point state at DrawHUD.
        # Frames are numbered from one in the log and zero in the movie.
        rows = capture_status(trace)
        expected = [n-1 for n,state,_,_ in rows if state in (2,4)]
        if not expected or expected[0]<1 or expected[0]>=300:
            raise ValueError("No sustained Sun transition to verify")
        title = colored_frames((120,18,580,36),0,320)
        if title!=expected:
            raise ValueError("HUD disagrees with the Sun state")
        first = expected[0]-1
        # Sample the central stripe and its right extension. The glove can
        # obscure either one when the strike crosses the camera.
        floor = [n for rect,start,count in sun_floor_regions(trace,first)
                 for n in colored_frames(rect,start,count)]
        if floor!=expected:
            raise ValueError("Floor disagrees with the Sun state")
        print("Sun HUD and seal",len(expected),"frames from",first+1)
        return
    if sun and wide:
        title = colored_frames((120,18,580,36),201,119)
        expected = [n for n in range(201,320) if 207<=n<222 or 225<=n<243 or n>=247]
        if title!=expected:
            raise ValueError("Missing wide court Sun advantage or contest")
        floor = colored_frames((408,110,870,462),201,119)
        # Opponents cross the right stripe at 208 and 220. All five
        # transitions remain visible, including both edges of each contest.
        if [n for n in floor if n not in (208,220)]!=[n for n in title if n not in (208,220)]:
            raise ValueError("Mismatched wide court floor and score")
        print("Wide court advantage transitions",207,222,225,243,247)
        return
    if sun:
        # The later defeat in the spaced approach leaves Sun on the point.
        # The right-hand floor stripe is clear until a shield crosses at 273.
        title = colored_frames((120,18,580,36),260,60)
        if title!=list(range(266,320)):
            raise ValueError("Missing or mistimed Sun advantage")
        for start,count in ((260,13),(310,10)):
            floor = colored_frames((48,32,1040,530),start,count)
            print("Sun seal window",start,"cyan floor frames",floor)
            if floor!=[i for i in title if start<=i<start+count]:
                raise ValueError("Mismatched Sun transition")
        return
    # A rival shield crosses the diamond mid-fight. Inspect the exposed stripe
    # just to its left on both edges of the status change.
    end = 228 if pair else 207
    title = colored_frames((120,18,580,36),184,end-182)
    if title!=list(range(186,end)):
        raise ValueError("Missing or mistimed Moon advantage")
    for start in (184,end-9):
        floor = colored_frames((48,32,854,514),start,11)
        print("Seal window",start,"red floor frames",floor)
        if floor!=[i for i in title if start<=i<start+11]:
            raise ValueError("Mismatched Dominion transition")


def capture(game, review, movie=None, moon=False, advance=False, fight=False, sound=False, stats=False, measure=False, hz=30, height=720, dawn=False, rival=False, require_face=False, controls=False, full_round=False, drive_return=False, check_guide=False, sightline=None, require_stride=False, require_plant=False, flat_light=None, sweep_pair=False, ally_spacing=False, capsule_only=False, require_equipment=False, fall=False, close_pass=False, corner=False, defense=False, crossfire=False, straight_guard=False, sliding_clock=False, escort=None, counter=False, support=False, weave=False, play_sera=False, hero_menu=False, support_kit=False, brawl=False, close_field=False, play_cass=False):
    width = height*16//9
    exe = game / "Fracture/Binaries/Win64/Fracture.exe"
    screens = game / "Fracture/Saved/Screenshots/Windows"
    existing = set(screens.glob("*.png"))
    log = game / "Fracture/Saved" / (uuid.uuid4().hex + ".log")
    args = [exe, "-RenderOffScreen", "-FractureCapture", "-unattended", "-nosplash",
            "-nosound", "-nop4", "-NoLiveCoding", "-NoCrashDialog", "-NoSteam",
            f"-ResX={width}", f"-ResY={height}", "-d3d11", "-ExecCmds=t.MaxFPS 45",
            "-NoScreenMessages", "-abslog=" + str(log)]
    if counter:
        args.extend(["-CaptureCorner","-CaptureCounter"])
    if escort:
        args.extend(["-CaptureCorner","-CaptureEscort"])
        if escort=="rear":
            args.append("-EscortFollow")
    if corner or defense:
        args.append("-CaptureCorner")
    if defense:
        args.append("-CaptureDefense")
        if crossfire:
            args.append("-CaptureCrossfire")
    if capsule_only:
        args.append("-CourtCapsuleOnly")
    if ally_spacing:
        args.extend(["-CourtSpacing","-CourtAllySpacing"])
    if sweep_pair:
        args.append("-CaptureSweepPair")
    if flat_light:
        args.append("-CaptureFlatLight")
    if sightline:
        args.extend(["-CaptureSightline","-BENCHMARK","-FPS=30"])
        if sightline in ("gear","gear-solid","gear-hidden"):
            args.append("-FrameAllyGear")
            if sightline=="gear-solid":
                args.append("-SolidAllyGear")
            if sightline=="gear-hidden":
                args.append("-HideArcProbe")
        if sightline in ("steps","diagonal"):
            args.append("-CaptureSteps")
            if sightline=="diagonal":
                args.append("-DiagonalSteps")
        if sightline=="lineup":
            args.extend(["-CourtSupport","-CaptureLineup"])
        if sightline=="signals":
            args.append("-CaptureSignals")
        if sightline=="solid":
            args.append("-SolidAllies")
    if fall:
        args.extend(["-CaptureRound","-CaptureFall","-BENCHMARK","-FPS=30"])
    if full_round:
        args.append("-CaptureRound")
        if drive_return:
            args.append("-CaptureReturn")
    if (measure or full_round) and not movie:
        args.extend(["-BENCHMARK",f"-FPS={hz}"])
    if hero_menu:
        args.append("-CaptureHeroMenu")
    if controls:
        args.append("-CaptureControls")
    if stats:
        args.append("-CourtStats")
    if moon:
        args.append("-CaptureMoon")
    if advance:
        args.append("-CaptureAdvance")
    if fight:
        args.extend(["-CaptureFight",f"-FightRate={hz}"])
        if play_cass:
            args.append("-PlayCass")
        if play_sera:
            args.append("-PlaySera")
            if support_kit:
                args.append("-CaptureSupportKit")
        if weave:
            args.append("-CaptureFightWeave")
        if close_field:
            args.append("-CloseField")
        if brawl:
            args.append("-CourtBrawl")
        if support:
            args.append("-CourtSupport")
        if straight_guard:
            args.append("-StraightGuard")
        if sliding_clock:
            args.append("-SlidingClock")
        if close_pass:
            args.append("-CaptureClosePass")
    if dawn:
        args.append("-CaptureDawn")
    if rival:
        args.append("-CaptureRivalDawn")
    inputs = ["-an"]
    if sound:
        args.append("-CourtMix=" + log.stem)
        raw = log.with_suffix(".f32")
        inputs = ["-f", "f32le", "-ar", "48000", "-ac", "2", "-i", raw, "-c:a", "aac", "-b:a", "192k"]
    if movie:
        if movie.exists() or any(path.name.startswith("MovieFrame") for path in existing):
            raise FileExistsError("Use an unused output path and an empty movie frame folder")
        args.extend(["-DUMPMOVIE", "-BENCHMARK", "-FPS=30"])
    subprocess.run(args, cwd=exe.parent, timeout=180, check=True,
                   creationflags=subprocess.CREATE_NO_WINDOW)
    text = log.read_text(encoding="utf8", errors="replace")
    if weave:
        print("Turning drill",check_weave(text),approach_stats(text,moon))
    if fight and ("Drill decision " in text or sliding_clock or hz in (64,144)):
        print("Decision timing",decision_timing(text,hz,sliding_clock,support,play_sera))
    if fight and ("Guard step " in text or "Guard contest " in text or straight_guard):
        print("Guard contests",guard_contests(text,straight_guard))
    if ally_spacing and "Court opposing slide active allies 1" not in text:
        raise ValueError("No ground spacing event recorded")
    if flat_light is not None and ("Basalt eclipse lighting ready" in text)==flat_light:
        raise ValueError("Unexpected court lighting mode")
    if full_round:
        if drive_return:
            print("Wave travel",check_return(text,moon),wave_entries(text,moon))
        print("Round and replay", check_round(text,moon))
    if controls:
        print("Controls checkpoints",check_controls(text))
    if hero_menu:
        print("Hero menu",check_hero_menu(text))
    if review and ("Basalt court visuals loaded" not in text or
                   f"Dominion seal ready at {POINT_RADIUS_CM:.1f} cm" not in text or
                   "Vael articulated hand ready. Bones 16" not in text or
                   text.count("Vael review mesh and six clips loaded") < 10 or
                   "missing usage flag SkeletalMesh" in text or "Failed to compile Material" in text):
        raise RuntimeError(f"Check imported review assets in {log}")
    if sightline in ("gear","gear-solid","gear-hidden") or escort or counter:
        if text.count("Vael friendly arc mask loaded")!=(0 if sightline=="gear-solid" else 5):
            raise ValueError("Incorrect friendly arc material count")
        check_dawn_arc(text)
    if sightline in ("steps","diagonal"):
        print("Step trace",log,check_steps(text))
        if require_plant or "Court plant " in text:
            motion = plant_motion(text)
            print("Ankle motion",motion)
            if require_plant:
                check_plant(motion)
    if sightline=="lineup":
        print("Lineup",check_lineup(text))
    if sightline=="signals" and observed_sweeps(text)!=[1,1]:
        raise ValueError("Expected a suppressed close cue and one cue per side")
    if sightline and text.count("Vael close ally mask loaded")!=(0 if sightline=="solid" else 10):
        raise ValueError("Unexpected friendly sightline material")
    if review:
        check_livery(text, moon)
        if require_equipment:
            counts = tuple(text.count("Vael "+label+" ready") for label in ("carried edge","first person equipment"))
            if counts != (6 if brawl else 8 if support else 10,0 if play_sera or play_cass else 1):
                raise ValueError(f"Equipment attachment count mismatch {counts}")
            if "Dawn Arc attached" in text:
                check_dawn_arc(text,support,play_sera or play_cass,brawl)
            print("Carried and first person equipment",counts)
        if require_stride:
            print('Evaluated leg poses',check_stride(text))
        if require_face:
            print('Evaluated facial poses',check_face(text))
    if measure:
        print("Approach trace",log,flush=True)
        print(approach_stats(text,moon,(320*hz+29)//30 if fight else 320),flush=True)
    if rival:
        samples = [tuple(map(float,line.split())) for line in re.findall(r"Dawn rival ([^\r\n]+)",text)]
        if (not any(t>4 for _,t,_ in samples) or not any(0<t<=4 for _,t,_ in samples) or
                any(g>0 for _,_,g in samples)):
            raise ValueError("Missing hostile warning, field or team isolation")
        if sound and text.count("Court cue 5 local 0")!=1:
            raise ValueError("Expected one remote Dawn cue")
        print("Visible rival Dawn samples",len(samples))
    if dawn:
        print("Dawn",check_dawn(text))
        if sound and text.count("Court cue 5 local 1")!=1:
            raise ValueError("Expected one local Dawn cue")
    fresh = sorted(set(screens.glob("*.png")) - existing)
    for frame in fresh:
        with frame.open("rb") as image:
            header = image.read(24)
        if len(header)!=24 or header[12:16]!=b"IHDR" or struct.unpack(">II",header[16:24])!=(width,height):
            raise RuntimeError(f"Unexpected capture dimensions in {frame}")
    if movie:
        if fresh != [screens / f"MovieFrame{i:05d}.png" for i in range(320)]:
            raise ValueError("Incomplete frame sequence")
        if sound:
            check_mix(raw, text, fight and not play_sera and not play_cass)
        if sweep_pair:
            check_sweep(screens,sweep_events(text),"Vael first person equipment ready" in text)
        if corner and "Veil boundary " in text:
            print("Guard light columns",check_veil_pixels(screens))
        if defense:
            check_defense_panel(screens)
            if crossfire:
                check_crossfire_arcs(screens)
        encode_fight(screens,inputs,movie)
        if support:
            if brawl:
                print("Cass",check_cass(text))
                if play_cass:
                    print("Player Cass",check_play_cass(text,int(moon)))
                    if require_stride:
                        print("Evaluated fan arm poses",check_fan_arm(text))
            print("Sera",check_sera(text,int(moon) if play_sera else None,brawl))
            if support_kit:
                print("Support kit",check_support_kit(text,int(moon)))
            if sound and not play_sera and not all(f"Court cue {i} local 0" in text for i in (14,15,16)):
                raise ValueError("Missing Sera audio")
        return text
    if fall:
        rows = re.findall(r"Court fall ([^\r\n]+)",text)
        if len(rows)!=1 or len(fresh)!=1:
            raise ValueError("Expected exactly one defeat and one recap screenshot")
        frame,packed,hits,loss,distance = map(float,rows[0].split())
        code=int(packed)
        if (not 0<frame<=1500 or not 0<=code<96 or code!=packed or hits<1 or
                not 0<loss<=39 or bool(code&16)!=(distance<POINT_RADIUS_CM)):
            raise ValueError("Invalid final position")
        print("Fall frame, sector, on point, reduced, bypassed",int(frame),code&15,
              bool(code&16),bool(code&32),bool(code&64),fresh[0])
        return fresh
    expected = 5 if drive_return else 3
    if len(fresh) != expected:
        raise RuntimeError(f"Expected {expected} new captures, check {log}")
    if check_guide:
        before, after = [arrow_tilt(frame,height) for frame in fresh[1:3]]
        print("Route arrow rightward slope",before,after)
        if abs(before)>.20 or not .28<after<1.1:
            raise ValueError("Expected an initial forward cue followed by a right turn")
    print(*fresh, sep="\n")
    return fresh


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--check-guide",action="store_true",help="Verify the first two route arrows in build 48+")
    parser.add_argument("--drive-return",action="store_true",help="Capture a straight run from the first wave spawn")
    corner_mode = parser.add_mutually_exclusive_group()
    parser.add_argument("--require-veil",action="store_true",help="Require guard visibility checks in build 115+")
    corner_mode.add_argument("--counter",action="store_true",help="Test release, resistance and point displacement")
    corner_mode.add_argument("--escort",choices=("front","rear"),help="Test directional ally protection from each role")
    corner_mode.add_argument("--crossfire",action="store_true",help="Check flank then frontal Veil in build 113+")
    corner_mode.add_argument("--defense",action="store_true",help="Check late presses from the defender's view in build 112+")
    corner_mode.add_argument("--corner",action="store_true",help="Check cover, Veil facing and Dawn in the isolated eastern peek")
    parser.add_argument("--close-pass",action="store_true",help="Use the build 105 turn settings for the Sun recap regression only")
    parser.add_argument("--fall",action="store_true",help="Capture the first defeat of the scripted offline player")
    parser.add_argument("--round",action="store_true",help="Play through the score limit and verify offline replay")
    parser.add_argument("--controls",action="store_true",help="Test the controls overlay without desktop input")
    parser.add_argument("--require-stride",action="store_true",help="Verify evaluated moving combat poses in a build 61+ fight")
    parser.add_argument("--require-equipment",action="store_true",help="Verify ten carried relics and the local equipment pair")
    parser.add_argument("--require-face",action="store_true",help="Verify evaluated expressions in a build 37+ fight")
    parser.add_argument("--check-sweep",action="store_true",help="Verify the cyan and gold Niagara sweeps on a 720p Sun fight movie")
    parser.add_argument("--check-seal",action="store_true",help="Check timing of the 720p Sun fight floor transition")
    parser.add_argument("--height",type=int,choices=(720,1080),default=720,help="Offscreen 16:9 capture height")
    parser.add_argument("--stats", action="store_true", help="Show the F6 timing panel")
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--movie", type=Path)
    parser.add_argument("--moon", action="store_true", help="Observe from the Moon spawn")
    parser.add_argument("--advance", action="store_true", help="Walk forward into the objective fight")
    spacing = parser.add_mutually_exclusive_group()
    spacing.add_argument("--capsule-only",action="store_true",help="Earlier ground movement for the Moon transition")
    spacing.add_argument("--ally-spacing",action="store_true",help="Enable spacing on trial builds")
    parser.add_argument("--check-sun-seal",action="store_true",help="Check the spaced Sun approach and floor timing")
    parser.add_argument("--sliding-clock",action="store_true",help="Compare the build 117 bot decision timer")
    parser.add_argument("--straight-guard",action="store_true",help="Baseline without outer lane guard footwork")
    parser.add_argument("--weave",action="store_true",help="Alternate strafes and countersteer through player input")
    parser.add_argument("--close-field",action="store_true",help="Advance an extra half-second as Sera in the mixed fight")
    parser.add_argument("--brawl",action="store_true",help="Add Cass and Sera to both teams")
    parser.add_argument("--support-kit",action="store_true",help="Check Grace and Daybreak with scripted ultimate charge")
    parser.add_argument("--play-cass",action="store_true",help="Exercise the player fan and local cues")
    parser.add_argument("--play-sera",action="store_true",help="Exercise the player support seat and local cues")
    parser.add_argument("--support",action="store_true",help="Check Sera on both teams in the offline opening")
    parser.add_argument("--fight", action="store_true", help="Run a fixed-step opening fight")
    parser.add_argument("--rival-dawn",action="store_true",help="Cast Dawn from the nearest visible opposing bot")
    parser.add_argument("--dawn", action="store_true",help="Give the local player one full charge in the offline fight")
    parser.add_argument("--sound", action="store_true", help="Record generated stereo offline for the clip")
    parser.add_argument("--measure",action="store_true",help="Run with fixed steps and summarize spacing")
    parser.add_argument("--hz",type=int,choices=(30,45,60,64,144),default=30)
    parser.add_argument("--hero-menu",action="store_true",help="Exercise both offline hero choices in a textured package")
    args = parser.parse_args()
    if args.play_cass:
        if args.play_sera or args.support_kit or args.weave or args.dawn or args.check_sweep or args.hz!=30 or not args.sound:
            parser.error("--play-cass needs --sound and its own 30 Hz fight")
        args.brawl=True
    if args.close_field and not (args.brawl and args.play_sera):
        parser.error("--close-field needs --brawl --play-sera")
    if args.brawl:
        args.support=True
        if args.support_kit: parser.error("Run --support-kit in the isolated Sera roster")
    if args.support_kit:
        args.play_sera=True
    if args.hero_menu:
        if args.review or args.play_sera:
            parser.error("Hero switching replaces the roster. Run separately from --review and --play-sera")
        args.controls=True
    if args.fall and (args.round or args.fight or args.movie or args.measure or args.controls or
                      args.advance or args.sound or args.hz!=30 or not args.review):
        parser.error("--fall needs --review and the default 30 Hz probe without other capture modes")
    if args.check_guide and not args.drive_return:
        parser.error("--check-guide requires --drive-return")
    if args.drive_return and not args.round:
        parser.error("--drive-return requires --round")
    if args.round and (args.movie or args.measure or args.fight or args.advance or args.controls or args.stats):
        parser.error("Use --round alone with optional --review, --height and --moon")
    if args.controls and (args.measure or args.fight or args.advance or args.sound or args.stats):
        parser.error("Use --controls separately from gameplay and audio tests")
    if (args.hz in (64,144) or args.sliding_clock) and not (args.fight and args.measure):
        parser.error("64/144 Hz or --sliding-clock requires --fight --measure")
    if args.hz != 30 and (not args.measure or not (args.advance or args.fight) or args.movie
                          or args.dawn or args.rival_dawn):
        parser.error("Use non-default rates with --measure and --advance or --fight without a movie or Dawn fixture")
    if (args.sound or (args.fight and not args.measure)) and not args.movie:
        parser.error("--sound requires --movie and --fight needs --movie or --measure")
    if args.advance and args.fight:
        parser.error("Choose either --advance or --fight")
    if args.rival_dawn and (args.dawn or not args.fight or args.check_seal):
        parser.error("Record the opposing Dawn in its own --fight run")
    if args.dawn and (not args.fight or args.check_seal):
        parser.error("--dawn requires --fight and a separate recording from --check-seal")
    if args.require_stride and not (args.review and args.fight):
        parser.error("--require-stride needs --review and --fight")
    if args.weave and (not args.fight or not args.movie or args.hz!=30 or args.check_sweep or args.check_seal):
        parser.error("--weave needs a separate 30 Hz --fight --movie")
    if args.play_sera:
        if not args.sound or args.weave or args.hz!=30 or args.dawn or args.check_sweep:
            parser.error("--play-sera needs --sound and its own 30 Hz fight")
        args.support=True
    if args.support and not (args.fight and args.review and args.movie and args.require_equipment):
        parser.error("--support requires --fight --review --movie and --require-equipment")
    if args.require_equipment and not (args.fight and args.review):
        parser.error("--require-equipment needs --review and --fight")
    if args.require_face and not (args.fight and args.review):
        parser.error("--require-face needs --review and --fight")
    if args.check_sweep and (not args.movie or not args.fight or args.moon or args.height!=720
                             or not args.sound or not args.review or args.dawn or args.rival_dawn):
        parser.error("--check-sweep requires a 720p Sun fight movie with --sound and --review")
    if args.check_sun_seal and (not args.check_sweep or args.check_seal or args.capsule_only):
        parser.error("--check-sun-seal requires --check-sweep with spacing and no Moon check")
    if args.check_seal and (not args.movie or not args.fight or args.moon or args.height!=720):
        parser.error("--check-seal requires a 720p Sun fight movie")
    if args.straight_guard and not (args.fight and args.measure):
        parser.error("--straight-guard requires --fight --measure")
    if args.require_veil and not args.corner:
        parser.error("--require-veil needs --corner")
    if args.corner or args.defense or args.crossfire or args.escort or args.counter:
        if not args.movie or args.height!=720 or args.moon or args.fight or args.measure or args.sound:
            parser.error("The pillar test needs its own 720p silent Sun movie")
        trace = capture(args.game.resolve(),True,args.movie,corner=args.corner,defense=args.defense or args.crossfire,
                        crossfire=args.crossfire,require_equipment=True,escort=args.escort,counter=args.counter)
        if args.counter:
            print("Push travel in cm and score gain",counter_results(trace))
        elif args.escort:
            print("Escorted ally losses",escort_results(trace))
        elif args.crossfire:
            print("Crossfire check passed with primary losses",crossfire_results(trace))
        elif args.defense:
            print("Late press losses",defense_results(trace))
        else:
            print("Corner sweep losses",corner_results(trace))
            if "Veil boundary " in trace or args.require_veil:
                print("Veil visible frames",veil_boundary(trace))
        raise SystemExit(0)
    if args.close_pass and not args.check_sun_seal:
        parser.error("--close-pass requires --check-sun-seal")
    trace = capture(args.game.resolve(), args.review, args.movie, args.moon, args.advance, args.fight, args.sound, args.stats, args.measure, args.hz, args.height,args.dawn,args.rival_dawn,args.require_face,args.controls,args.round,args.drive_return,args.check_guide,require_stride=args.require_stride,sweep_pair=args.check_sweep,ally_spacing=args.ally_spacing,capsule_only=args.capsule_only,require_equipment=args.require_equipment,fall=args.fall,close_pass=args.close_pass,straight_guard=args.straight_guard,sliding_clock=args.sliding_clock,support=args.support,weave=args.weave,play_sera=args.play_sera,hero_menu=args.hero_menu,support_kit=args.support_kit,brawl=args.brawl,close_field=args.close_field,play_cass=args.play_cass)
    if args.check_seal or args.check_sun_seal:
        check_seal(args.game.resolve()/"Fracture/Saved/Screenshots/Windows",args.check_sweep,args.check_sun_seal,wide=True,trace=trace)
