"""Ten or twelve offscreen Development players against an editor authority or cooked listen host."""
import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
import json
import math
from statistics import median
from pathlib import Path
import re
import shutil
import time
import subprocess

import reversals
from capture import POINT_RADIUS_CM, verify_movie
from smoke import (Session, motion_metrics, movement_warnings, tick_report,
                   wave_returns, correction_stats, remote_updates)


def group(path):
    data = defaultdict(list)
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, value = line.split(",", 1)
        player = int(key)
        if player < 0:
            raise ValueError("Missing player identity")
        data[player].append(value)
    return dict(data)


def seated(rows, sides, listen, size=5):
    expected = set(sides) | {"server"}
    if set(rows) != expected:
        return False
    count = len(sides)
    sun = sum(side == 0 for side in sides.values())
    host = rows["server"]
    for name, r in rows.items():
        if (r.server != int(name == "server") or r.authority != r.server or
                r.players != count or r.owned != sides.get(name, -1)):
            return False
        if not count:
            if r[4:12] != (0,)*8:
                return False
        elif (r.sun, r.moon, r.sun_bots, r.moon_bots) != (size, size, size-sun, size-(count-sun)):
            return False
        if max(abs(r.sun_score-host.sun_score), abs(r.moon_score-host.moon_score)) > 3:
            return False
    return ("server" in sides) == listen


def film_counts(stamps):
    # Keep consecutive frames until the capture clock differs from the
    # video clock by a full frame. Rounding each sample independently
    # alternates skips and repeats around a half-frame phase offset.
    if tick_report(stamps,10)["seconds"]>20:
        raise ValueError("Unexpected film duration")
    indices = [0]
    for previous,stamp in zip(stamps,stamps[1:]):
        target = (stamp-stamps[0])*60
        following = indices[-1]+1
        late = stamp-previous>=2/60 or abs(following-target)>=1
        slot = round(target) if late else following
        indices.append(max(indices[-1],slot))
    return [b-a for a,b in zip(indices,indices[1:])]+[1]


def authority_floor(stamps):
    """Check the elapsed time of every run of 60 consecutive simulation intervals."""
    if len(stamps)<61 or not all(map(math.isfinite,stamps)) or any(
            a>=b for a,b in zip(stamps,stamps[1:])):
        raise ValueError("Need 60 ordered server intervals")
    spans = [b-a for a,b in zip(stamps,stamps[60:])]
    longest = max(spans)
    # Timestamps are recorded in seconds. Ignore floating-point subtraction noise.
    misses = sum(t>1.+1e-9 for t in spans)
    return dict(windows=len(spans), overOneSecond=misses,
                worstMs=1000*longest, slowestHz=60/longest,
                startSec=stamps[spans.index(longest)]-stamps[0])


def slowest_window(stamps, rate):
    # Slide by one interval so a hitch crossing a reporting boundary still counts.
    span = round(rate/4)
    if (span < 1 or len(stamps)<=span or not all(map(math.isfinite, stamps))
            or any(a>=b for a,b in zip(stamps,stamps[1:]))):
        raise ValueError("Invalid short window trace")
    index = max(range(len(stamps)-span), key=lambda i: stamps[i+span]-stamps[i])
    seconds = stamps[index+span]-stamps[index]
    return dict(intervals=span, startSec=stamps[index]-stamps[0],
                durationMs=seconds*1000, hz=span/seconds)


def frame_overlap(stamps, frames):
    # The two clocks come from the same client process. Never subtract
    # overlaps from delay or discard samples from the delivery judge.
    if len(frames)<2 or any(not math.isfinite(t) for t in frames) or any(
            b<=a for a,b in zip(frames,frames[1:])):
        raise ValueError("Invalid client frame trace")
    pauses = [(a,b) for a,b in zip(frames,frames[1:]) if b-a>.025]
    coincident = 0
    maximum = longest = 0.
    for a,b in zip(stamps,stamps[1:]):
        if a<=0 or b<=0 or b-a<=.05:
            continue
        shared = max((min(b,end)-max(a,start) for start,end in pauses
                      if start<b and end>a),default=0.)
        coincident += shared>=.025
        maximum = max(maximum,shared)
        if shared<.025:
            longest = max(longest,b-a)
    return dict(overlapCount=coincident,maxOverlapMs=maximum*1000,
                maxOtherGapOver50Ms=longest*1000)


def frame_delivery(stamps, frames):
    """Count distinct receiving game frames within contiguous moving runs."""
    previous = None
    gaps = []
    batched = 0
    for t in stamps:
        index = bisect_left(frames,t)
        if t<=0 or index==0 or index==len(frames):
            previous = None
            continue
        if previous is not None:
            if index==previous:
                batched += 1
            else:
                gaps.append(1000*(frames[index]-frames[previous]))
        previous = index
    if not gaps:
        raise ValueError("Missing frame delivery intervals")
    gaps.sort()
    # Time beyond the delivery budget between fresh receiving frames.
    # A 60 ms interval contributes 25 ms. Ignore breaks in continuous motion.
    span = sum(gaps)
    return dict(intervals=len(gaps),batched=batched,meanHz=1000*len(gaps)/span,
                spanMs=span,excess35Ms=sum(max(0.0,g-35) for g in gaps),
                p99Ms=gaps[math.ceil(.99*len(gaps))-1],maxMs=gaps[-1])


def shared_gaps(traces):
    """Probe other moving streams at each long gap's midpoint on the local Windows clock."""
    clocks = {}
    probes = []
    for key, stamps in traces.items():
        ticks = list(map(abs,stamps))
        if len(ticks)<2 or any(not t or not math.isfinite(t) for t in ticks) or any(
                b<a for a,b in zip(ticks,ticks[1:])):
            raise ValueError("Invalid shared movement clock")
        clocks[key] = ticks
        probes.extend((key,(a+b)/2) for a,b in zip(stamps,stamps[1:])
                      if a>0 and b>0 and (b-a)*1000>50)
    if not clocks or max(ts[0] for ts in clocks.values())>=min(ts[-1] for ts in clocks.values()):
        raise ValueError("No common movement clock window")
    counts = {k:dict(moving=0, long=0) for k in ("sameOrigin","sameObserver","neither")}
    for (observer,origin),mid in probes:
        for key, ticks in clocks.items():
            if key==(observer,origin):
                continue
            i = bisect_left(ticks,mid)
            if not 0<i<len(ticks):
                continue
            a,b = traces[key][i-1:i+1]
            if a<0 or b<0:
                continue
            category = "sameOrigin" if key[1]==origin else "sameObserver" if key[0]==observer else "neither"
            counts[category]["moving"] += 1
            counts[category]["long"] += (b-a)*1000>50
    for group_counts in counts.values():
        n = group_counts["moving"]
        group_counts["fraction"] = group_counts["long"]/n if n else None
    return dict(probes=len(probes), **counts)


def streams(path, ids, own, frames=None, remote_traces=None):
    traces = group(path)
    if set(traces) != set(ids)-{own}:
        raise ValueError(f"Incorrect remote identities for {own}: {set(traces)}")
    views = {}
    for key, raw in traces.items():
        stamps = list(map(float,raw))
        views[key] = remote_updates(stamps)
        if remote_traces is not None:
            remote_traces[own,key] = stamps
        if frames is not None:
            views[key]["frameOverlap"] = frame_overlap(stamps,frames)
            views[key]["frameDelivery"] = frame_delivery(stamps,frames)
    return views


def gap_motion(stamps, lines, buckets):
    """Classify steady visual steps on the observer's clock, once per frame."""
    ticks = list(map(abs,stamps))
    if not ticks or not all(t>0 and math.isfinite(t) for t in ticks) or any(
            a>b for a,b in zip(ticks,ticks[1:])):
        raise ValueError("Invalid arrival order")
    ends = [b for a,b in zip(stamps,stamps[1:]) if a>0 and b>0 and b-a>.050]
    previous = None
    for line in lines:
        row = tuple(map(float,line.split(",")))
        t,x,y,m,n,u,v = row
        if not all(map(math.isfinite,row)) or (previous and t<=previous[0]):
            raise ValueError("Invalid visual clock or position")
        if previous:
            last,px,py,pm,pn,pu,pv = previous
            dt = t-last
            if (ticks[0]<=last and t<=ticks[-1] and math.hypot(pu,pv)>=200 and
                    math.hypot(u-pu,v-pv)<=10):
                # A returning packet takes priority over another gap starting.
                j = bisect_right(ends,t)
                i = bisect_right(ticks,t)
                if j and ends[j-1]>last:
                    phase = "arrival"
                elif j and t-ends[j-1]<=.050:
                    phase = "recovery"
                elif i<len(ticks) and stamps[i]>0 and stamps[i-1]>0 and t-ticks[i-1]>.050:
                    phase = "late"
                else:
                    phase = "other"
                buckets[phase].append((math.hypot(x-px-pu*dt,y-py-pv*dt),
                                       math.hypot(m-pm-pu*dt,n-pn-pv*dt)))
        previous = row
    if not previous or previous[0]<ticks[0] or float(lines[0].split(",")[0])>ticks[-1]:
        raise ValueError("No common visual clock")


def gap_summary(buckets):
    result = {}
    for phase,rows in buckets.items():
        if not rows:
            continue
        stats = result[phase] = dict(frames=len(rows))
        for field,values in zip(("capsule","mesh"),zip(*rows)):
            ordered = sorted(values)
            stats[field] = dict(p99Cm=ordered[math.ceil(.99*len(rows))-1],
                                above5Cm=sum(d>5 for d in values),maxCm=ordered[-1])
    return result


def continuity_reference(lines, shifts):
    """Subtract the actual visual adjustment. Preserve the frame and capsule samples."""
    if len(lines)!=len(shifts):
        raise ValueError("Missing continuity samples")
    raw = []
    peak = 0.
    previous = None
    transitions, following = [], []
    until = -math.inf
    for line,shift in zip(lines,shifts):
        t,x,y,m,n,u,v = map(float,line.split(","))
        stamp,dx,dy = map(float,shift.split(","))
        size = math.hypot(dx,dy)
        if stamp!=t or not size<=1.50001:
            raise ValueError("Unmatched or oversized pose adjustment")
        if size and math.hypot(m-x,n-y)>20.002:
            raise ValueError("Adjusted pose outside distance bound")
        peak = max(peak,size)
        raw.append(f"{t},{x},{y},{m-dx},{n-dy},{u},{v}")
        if previous:
            a,b,pu,pv,pdx,pdy = previous
            step = math.hypot(m-a,n-b)
            extra = step-math.hypot(m-a-dx+pdx,n-b-dy+pdy)
            if step>=40:
                until = -math.inf
            elif math.hypot(u-pu,v-pv)>40:
                transitions.append(extra)
                until = t+.05
            elif t<=until:
                following.append(extra)
        previous = m,n,u,v,dx,dy
    return displacement(raw),dict(maxShiftCm=peak,turns=len(transitions),
                                  maxAddedStepCm=max([0.]+transitions),
                                  largerSteps=sum(d>.5 for d in transitions),
                                  following=len(following),largerFollowing=sum(d>.5 for d in following))


def displacement(lines):
    # Compare horizontal displacement against continuing the previous velocity.
    # Changes in direction and starts/stops are excluded from this diagnostic.
    previous = None
    capsule, model, offset, changes = [], [], [], []
    signed_distance_time = moving_time = 0.
    prior_step = None
    large_seconds = longest = run = 0.
    for line in lines:
        row = tuple(map(float,line.split(",")))
        t,x,y,mx,my,vx,vy = row
        if not all(map(math.isfinite,row)):
            raise ValueError("Invalid proxy frame")
        if previous:
            last,px,py,pmx,pmy,u,v = previous
            dt = t-last
            if dt <= 0:
                raise ValueError("Invalid frame order")
            # Track sustained separation through turns too, but never bridge death or idle.
            if (math.hypot(u,v)>=100 and math.hypot(vx,vy)>=100 and
                    math.hypot(mx-x,my-y)>20 and math.hypot(pmx-px,pmy-py)>20):
                run += dt
                large_seconds += dt
                longest = max(run,longest)
            else:
                run = 0.
            if math.hypot(u,v)>=200 and math.hypot(vx-u,vy-v)<=10:
                capsule.append(math.hypot(x-px-u*dt,y-py-v*dt))
                model.append(math.hypot(mx-pmx-u*dt,my-pmy-v*dt))
                offset.append(math.hypot(mx-x,my-y))
                # Positive behind, negative ahead. Weight by duration so a
                # burst of short frames cannot dominate the estimate.
                signed_distance_time += dt*((x-mx)*u+(y-my)*v)/math.hypot(u,v)
                moving_time += dt
                # Compare actual mesh displacement to continuation of its
                # own previous step, accounting for different frame lengths.
                if prior_step is not None:
                    changes.append(math.hypot(mx-pmx-prior_step[0]*dt,my-pmy-prior_step[1]*dt))
                prior_step = ((mx-pmx)/dt,(my-pmy)/dt)
            else:
                prior_step = None
        previous = row
    if len(model)<100:
        raise ValueError("Too few steady proxy frames")
    def summary(values):
        values.sort()
        return dict(p99Cm=values[math.ceil(.99*len(values))-1],maxCm=values[-1],
                    above5Cm=sum(x>5 for x in values))
    return dict(meanTrailingCm=signed_distance_time/moving_time,
                frames=len(model),capsule=summary(capsule),mesh=summary(model),offset=summary(offset),
                triples=len(changes),stepChange=summary(changes) if changes else None,
                movingAbove20cmMs=large_seconds*1000,longestAbove20cmMs=longest*1000)


def life_times(lines):
    """Quarter-second authority samples. Damage received can follow first enemy contact."""
    lives = []
    previous = None
    for line in lines:
        row = tuple(map(float,line.split(",")))
        t, side, x, y = row[:4]
        hp = row[8]
        if (not all(map(math.isfinite,row)) or not 0<=hp<=320 or t<0 or
                (previous and (t<=previous[0] or side!=previous[1]))):
            raise ValueError("Invalid life trace")
        if hp>0 and (not previous or previous[8]==0):
            lives.append(dict(start=t, point=None, damage=None, defeat=None))
        if previous and previous[8]>0 and hp<previous[8]:
            if lives[-1]["damage"] is None:
                lives[-1]["damage"] = t
            if hp==0:
                lives[-1]["defeat"] = t
        if hp>0 and math.hypot(x,y)<POINT_RADIUS_CM and lives[-1]["point"] is None:
            lives[-1]["point"] = t
        previous = row
    if not lives:
        raise ValueError("No lives observed")
    return lives


def move_cadence(lines, times):
    """Report server ticks with fresh movement. Several moves may share a tick."""
    previous = None
    seconds = longest = stale = 0.
    scheduled = passes = 0
    intervals = received = processed = moved = 0
    for line in lines:
        index, raw = line.split(",",1)
        tick = int(index)
        row = tuple(map(float,raw.split(",")))
        incoming, accepted, x, y, speed = row[:5]
        if len(row) not in (5,7) or (previous and len(previous[1])!=len(row)):
            raise ValueError("Inconsistent replication trace")
        if len(row)==7 and (row[5]<0 or not row[5].is_integer() or row[6]<=0 or
                            (previous and (row[5]<previous[1][5] or row[6]!=previous[1][6]))):
            raise ValueError("Invalid replication counter or frequency")
        if not 0 <= tick < len(times) or not all(map(math.isfinite,row)) or speed < 0:
            raise ValueError("Invalid server move sample")
        if previous:
            last, old = previous
            if tick != last+1:
                raise ValueError("Missing or duplicate server move tick")
            if speed >= 100 and old[4] >= 100:
                dt = times[tick]-times[last]
                seconds += dt
                intervals += 1
                if len(row)==7:
                    scheduled += row[5]>old[5]
                    passes += row[5]-old[5]
                received += incoming != old[0]
                processed += accepted != old[1]
                moved += (x,y) != old[2:4]
                stale = stale+dt if accepted == old[1] else 0.
                longest = max(longest,stale)
            else:
                stale = 0.
        previous = tick,row
    if seconds < 5 or previous[0] != len(times)-1:
        raise ValueError("Insufficient server movement coverage")
    replication = {}
    if len(row)==7:
        if not scheduled:
            raise ValueError("No replication passes while moving")
        replication = dict(pawnHz=row[6],scheduledHz=scheduled/seconds,passesHz=passes/seconds)
    return dict(**replication,movingSeconds=seconds,intervals=intervals,receivedHz=received/seconds,
                processedHz=processed/seconds,positionHz=moved/seconds,
                unchangedTicks=intervals-processed,longestUnchangedMs=longest*1000)


def burst_report(log, players):
    stats = {}
    for line in re.findall(r"Court burst ([^\r\n]+)",log):
        player, packets, held, later, cancelled, total, peak = line.split()
        key,n,k,m,c = map(int,(player,packets,held,later,cancelled))
        wait,high = float(total),float(peak)
        if (key in stats or not 0<=m<=k<=n or n<1 or not 0<=c<=n-k or
                not 0<=high<=wait<math.inf or wait>high*k+.001*(1+k)):
            raise ValueError("Invalid burst timing")
        stats[key] = dict(packets=n,processedAfterHold=k,nextFrame=m,cancelled=c,
                          waitTotalMs=wait,maxWaitMs=high)
    if set(stats)!=set(players):
        raise ValueError("Missing burst timing by player")
    def add(field):
        return sum(r[field] for r in stats.values())
    return dict(players=stats,arrivals=add("packets"),held=add("processedAfterHold"),
                nextFrame=add("nextFrame"),cancelled=add("cancelled"),
                meanAddedMs=add("waitTotalMs")/add("packets"),
                meanHeldMs=add("waitTotalMs")/add("processedAfterHold") if add("processedAfterHold") else None,
                maxWaitMs=max(r["maxWaitMs"] for r in stats.values()))


def sweep_response(log):
    rows = re.findall(r"Sweep response prep_ms ([\d.-]+) observed_ms ([\d.]+) confirmed ([01]) glove ([01])\b",log)
    if not rows or len(rows)!=log.count("Sweep response "):
        raise ValueError("Missing or malformed sweep response")
    prep, observed = [], []
    for first, update, confirmed, glove in rows:
        a,b = float(first),float(update)
        if glove!="1" or not (a==-1 or 0<=a<=b) or not 0<=b<math.inf:
            raise ValueError("Invalid glove or sweep timing")
        if a>=0:
            prep.append(a)
        if confirmed=="1":
            observed.append(b)
    observed.sort()
    return dict(presses=len(rows), windups=len(prep), confirmed=len(observed),
                medianPrepMs=median(prep) if prep else None, maxPrepMs=max(prep,default=None),
                medianObservedMs=median(observed) if observed else None,
                p95ObservedMs=observed[math.ceil(.95*len(observed))-1] if observed else None,
                maxObservedMs=max(observed,default=None),
                observedOver200Ms=sum(x>200 for x in observed),
                unconfirmed=len(rows)-len(observed))


def buffered_sweeps(server, seats):
    last, delays = {}, []
    for line in re.findall(r"Court buffered ([^\r\n]+)",server):
        seat, ready, now, swing = line.split()
        seat = int(seat)
        ready, now, swing = map(float,(ready,now,swing))
        if (seat not in seats or not 0 <= now-ready <= .05001 or now != swing
                or not swing-last.get(seat,-1) >= .6222):
            raise ValueError("Invalid buffered sweep")
        last[seat] = swing
        delays.append((now-ready)*1000)
    if not delays:
        raise ValueError("No released taps consumed")
    return dict(seats=len(last), consumed=len(delays), medianAfterReadyMs=median(delays),
                maxAfterReadyMs=max(delays))


def sweep_alignment(server, logs, sides, expected=38):
    """Join reliable individual presses to the authoritative damage list on one machine."""
    if "Court repeated tap" in server:
        raise ValueError("Held attack in single tap trial")
    verdicts = {}
    for line in re.findall(r"Court verdict ([^\r\n]+)",server):
        key,seq,stamp,state,count,*hits = line.split()
        pair = int(key),int(seq)
        targets = set(map(int,hits))
        if (pair in verdicts or state not in ("swing","blocked","down") or
                len(hits)!=len(targets) or len(hits)!=int(count) or (targets and state!="swing")):
            raise ValueError("Invalid server verdict")
        verdicts[pair] = float(stamp),state,targets
    recovered = defaultdict(set)
    for line in re.findall(r"Court recovered ([^\r\n]+)",server):
        key,seq,target,age,shift = line.split()
        pair = int(key),int(seq)
        target = int(target)
        if (pair not in verdicts or target not in verdicts[pair][2] or target in recovered[pair]
                or not 0<float(age)<=.060 or not 0<=float(shift)<=24):
            raise ValueError("Invalid historical sweep contact")
        recovered[pair].add(target)
    # A buffered swing can resolve after the reliable press has returned.
    # Keep the original receipt time for input latency, then join its actual hit set.
    deferred = []
    for line in re.findall(r"Court deferred ([^\r\n]+)",server):
        key,seq,stamp,count,*hits = line.split()
        pair = int(key),int(seq)
        if pair not in verdicts or verdicts[pair][1]!="blocked":
            raise ValueError("Orphan or duplicate buffered contact")
        start = verdicts[pair][0]
        delay = float(stamp)-start
        targets = set(map(int,hits))
        if not 0<=delay<=.20 or len(targets)!=int(count) or len(targets)!=len(hits):
            raise ValueError("Invalid buffered contact")
        deferred.append(1000*delay)
        verdicts[pair] = start,"swing",targets
    if set(verdicts)!={(key,i) for key in logs for i in range(1,expected+1)}:
        raise ValueError("Missing or unexpected server input")
    counts = dict(swing=0,blocked=0,down=0,aliveDisagreement=0,hits=0,poseFlips=0,presses=0)
    paths = {path:dict(matches=0,extra=0,missing=0,exactSwings=0) for path in ("capsule","reference","shown")}
    history = dict(added=0,shown=0,liveExact=0)
    bit_count = None
    delays = []
    for owner,log in logs.items():
        rivals = {k for k in sides if sides[k]!=sides[owner]}
        rows = re.findall(r"Court tap ([^\r\n]+)",log)
        if len(rows)!=expected:
            raise ValueError("Missing local presses")
        for i,line in enumerate(rows,1):
            key,seq,stamp,alive,*entries = line.split()
            end,state,hits = verdicts[owner,i]
            delay = 1000*(end-float(stamp))
            if ((int(key),int(seq))!=(owner,i) or alive not in ("0","1") or not 0<=delay<800
                    or not hits<=rivals or len(entries)!=len(rivals)):
                raise ValueError("Invalid press identity, timing or target")
            samples = {}
            for entry in entries:
                target,*bits = map(int,entry.split(","))
                if bit_count is None:
                    bit_count = len(bits)
                    if bit_count==6:
                        paths["eye23"] = dict(matches=0,extra=0,missing=0,exactSwings=0)
                        counts["eyeFlips"] = 0
                if len(bits)!=bit_count or bit_count not in (5,6) or not set(bits)<={0,1}:
                    raise ValueError("Invalid target state")
                samples[target] = bits
            if set(samples)!=rivals:
                raise ValueError("Incomplete rival set")
            counts["presses"] += 1
            counts[state] += 1
            counts["aliveDisagreement"] += (alive=="0")!=(state=="down")
            delays.append(delay)
            if state!="swing":
                continue
            counts["hits"] += len(hits)
            for index,stats in enumerate(paths.values(),2):
                predicted = {k for k,b in samples.items() if alive=="1" and b[0] and b[1] and b[index]}
                if index==4:
                    added = recovered[owner,i]
                    history["added"] += len(added)
                    history["shown"] += len(added & predicted)
                    history["liveExact"] += predicted==(hits-added)
                stats["matches"] += len(hits & predicted)
                stats["extra"] += len(predicted-hits)
                stats["missing"] += len(hits-predicted)
                stats["exactSwings"] += predicted==hits
            if bit_count==6:
                counts["eyeFlips"] += sum(b[4]!=b[5] and b[0] and b[1] and alive=="1" for b in samples.values())
            counts["poseFlips"] += sum(b[3]!=b[4] and b[0] and b[1] and alive=="1" for b in samples.values())
    if not counts["hits"]:
        raise ValueError("No actual sweep contacts")
    delays.sort()
    return dict(**counts,paths=paths,history=history,deferred=len(deferred),maxDeferredMs=max(deferred,default=0.),medianInputMs=median(delays),maxInputMs=delays[-1],
                p95InputMs=delays[math.ceil(.95*len(delays))-1],
                p99InputMs=delays[math.ceil(.99*len(delays))-1],
                over100Ms=sum(d>100 for d in delays),over200Ms=sum(d>200 for d in delays))


def push_windows(log, owner, lines, cap, baseline=False):
    """Measure replay steps near confirmed pushes in owner frame numbers."""
    received = []
    motions = {}
    for row in re.findall(r"Court push motion ([^\r\n]+)",log):
        player,stamp,frame,age = row.split()
        if int(player)!=owner or stamp in motions or not 0<=float(age)<.325 or baseline:
            raise ValueError("Unexpected predicted push")
        motions[stamp] = (int(frame),float(age))
    for row in re.findall(r"Court push frame ([^\r\n]+)",log):
        player,stamp,frame = row.split()
        if int(player)!=owner or any(s==stamp for s,_ in received):
            raise ValueError("Unexpected pushed frame")
        received.append((stamp,int(frame)))
    if len(received)!=log.count("Court push received ") or set(motions)-{s for s,_ in received}:
        raise ValueError("Unmatched push frame")
    if not received:
        return []
    # Include corrections just before the replicated HUD update. Count
    # discontinuities separately and never interpolate across a missed sample.
    steps = {}
    locations = {}
    previous = None
    for line in lines:
        frame,*values = line.split(",")
        frame = int(frame)
        x,y,z,ex,ey,ez,*shift = map(float,values)
        offset = (ex-x,ey-y,ez-z-46)
        locations[frame] = (x,y)
        if previous and frame==previous[0]+1:
            steps[frame] = (math.hypot(*shift),math.hypot(*(d+b-a for d,a,b in zip(shift,previous[1],offset))))
        previous = (frame,offset)
    results = []
    for stamp,frame in received:
        first,age = motions.get(stamp,(frame,None))
        lo,hi = min(first,frame)-math.ceil(cap*.05),max(first,frame)+math.ceil(cap*.45)
        samples = [steps[k] for k in range(lo,hi+1) if k in steps]
        # A flat camera trace is ambiguous without actual movement. This
        # includes steering and contacts. It is not a free-space distance.
        net = math.dist(locations[lo],locations[hi]) if lo in locations and hi in locations else None
        results.append(dict(planarTravelCm=net,owner=owner,stamp=float(stamp),age=age,cap=cap,samples=len(samples),
                            missing=hi-lo+1-len(samples),discontinuities=sum(a>40.001 for a,b in samples),
                            peakCm=max((b for a,b in samples),default=None),
                            rawPeakCm=max((a for a,b in samples),default=None),
                            over10=sum(b>10 for a,b in samples)))
    return results


def counter_outcomes(server,logs):
    """Require one owner confirmation at each end of every dedicated server push."""
    pairs = []
    for row in re.findall(r"Court push pair ([^\r\n]+)",server):
        a,b,t = row.split()
        a,b,t = int(a),int(b),float(t)
        if a==b or a not in logs or b not in logs or not 0<t<math.inf:
            raise ValueError("Invalid push participant or time")
        pairs.append((a,b,t))
    if not pairs:
        raise ValueError("No server pushes")
    for column,name in enumerate(("sent","received")):
        expected = [(pair[column],pair[2]) for pair in pairs]
        if len(expected)!=len(set(expected)):
            raise ValueError("Duplicate push")
        seen = []
        for owner,log in logs.items():
            for row in re.findall(r"Court push "+name+r" ([^\r\n]+)",log):
                player,stamp = row.split()
                if int(player)!=owner:
                    raise ValueError("Push appeared on wrong client")
                seen.append((owner,float(stamp)))
        if sorted(expected)!=sorted(seen):
            raise ValueError(f"Push {name} mismatch {len(seen)} of {len(expected)}")
    return dict(pairs=len(pairs),senders=len({a for a,_,_ in pairs}),recipients=len({b for _,b,_ in pairs}))


def incoming_outcomes(server,logs):
    """Match replicated defender state. Several hits can share one tick."""
    def events(log,owner=None):
        for line in re.findall(r"Court incoming ([^\r\n]+)",log):
            player,time,sector,kind,other_time,other = line.split()
            player,time,sector,kind = int(player),float(time),int(sector),int(kind)
            other_time,other = float(other_time),int(other)
            if owner is None and player not in logs:  # listen host
                continue
            if (owner is not None and owner!=player or not 0<=time<math.inf or not 0<=sector<16
                    or kind not in (1,2,4,8) or not -10<=other_time<=time
                    or (other==0 and other_time!=-10)
                    or (other!=0 and (other_time<0 or other>>4 not in (1,2,4,8)))):
                raise ValueError("Invalid incoming impact")
            yield player,time,sector,kind,other_time,other

    truth = list(events(server))
    seen = [event for owner,log in logs.items() for event in events(log,owner)]
    if not truth or not seen or not set(seen)<=set(truth):
        raise ValueError("Missing or mismatched defender state")
    hits = {(p,t,s,k) for p,t,s,k,_,_ in truth}
    primary = {(p,t,s,k) for p,t,s,k,_,_ in seen}
    retained = {(p,ot,v&15,v>>4) for p,t,s,k,ot,v in seen
                if v and t-ot<.68 and 2<=abs(s-(v&15))<=14}
    if not retained<=hits:
        raise ValueError("Unknown retained impact")
    missing = hits-primary-retained
    # Report overlaps separately without giving credit for a missing event.
    adjacent = sum(any(p==q and t==u and k==other_kind and abs(s-r) in (1,15)
                       for q,u,r,other_kind in primary)
                   for p,t,s,k in missing)
    return dict(sent=len(truth),distinct=len(hits),primary=len(primary),retained=len(retained),
                recovered=len(retained-primary),missing=len(missing),missingAdjacentSameTick=adjacent,
                retainedFlanks=sum(k==8 for _,_,_,k in retained))


def contact_outcomes(server,logs):
    """Match individual authoritative confirmations to the owning peers."""
    def events(log,owner=None):
        hits = {}
        for line in re.findall(r"Court outcome ([^\r\n]+)",log):
            player,stamp,count,flags = line.split()
            key = int(player),float(stamp)
            count,flags = int(count),int(flags)
            if (key in hits or key[0] not in logs or not 0<=key[1]<math.inf or
                    not 1<=flags<=15 or not flags.bit_count()<=count<=6 or
                    (owner is not None and key[0]!=owner)):
                raise ValueError("Invalid, duplicate or foreign contact")
            hits[key] = count,flags
        return hits

    truth = events(server)
    seen = {}
    for player,log in logs.items():
        seen.update(events(log,player))
    if not truth or not seen or any(truth.get(key)!=value for key,value in seen.items()):
        raise ValueError("Unmatched or missing strike confirmation")
    counts = dict(plain=0,veil=0,dawn=0,flank=0,mixed=0)
    for _,flags in seen.values():
        counts[{1:"plain",2:"veil",4:"dawn",8:"flank"}.get(flags,"mixed")] += 1
    return dict(sent=len(truth),observed=len(seen),missing=len(truth)-len(seen),kinds=counts)


def finish_events(log, owner=None):
    events = {}
    for line in re.findall(r"Court finish ([^\r\n]+)",log):
        key, local, stamp, count = line.split()
        pair = (int(key),float(stamp))
        if (pair in events or not 0<=pair[1]<float("inf") or not 1<=int(count)<=6 or
                (owner is not None and (local!="1" or pair[0]!=owner))):
            raise ValueError("Invalid, duplicate or foreign final blow")
        events[pair] = int(count)
    return events


def check_finishes(host, peer, owner):
    expected = {k:v for k,v in host.items() if k[0]==owner}
    received = finish_events(peer,owner)
    if received!=expected:
        raise ValueError(f"Final blow mismatch for {owner}: {expected} vs {received}")
    return sum(received.values())


def pacing_reports(log):
    samples = re.findall(r"Court pacing (\d+) (\S+) (\S+)",log)
    if len(samples)<25:
        raise ValueError("Missing client timing reports")
    ids, rates, peaks = [], [], []
    for serial, rate, peak in samples:
        seq, hz, ms = int(serial), float(rate), float(peak)
        if not (0<=seq<=65535 and 0<hz<1000 and 0<ms<60000 and hz*ms>=999):
            raise ValueError("Invalid client timing report")
        if ids and not 0 < (seq-ids[-1])%65536 <= 2:
            raise ValueError("Stale or discontinuous client timing reports")
        ids.append(seq)
        rates.append(hz)
        peaks.append(ms)
    return dict(reports=len(samples),minimumHz=min(rates),averageHz=sum(rates)/len(rates),
                maximumMs=max(peaks))


def dawn_reports(log, expected, size=5):
    rows = re.findall(r"Court dawn ([^\r\n]+)",log)
    fields = re.findall(r"Court fields (\d+) (\d+)",log)
    if len(rows)!=expected or len(fields)!=expected or expected<180:
        raise ValueError("Incomplete extended field samples")
    warning = active = own = allied = 0
    peak = peak_visible = 0
    highest_charge = 0.
    first = None
    for line,(total,visible) in zip(rows,fields):
        t,charge,left,guard,shown,hp = map(float,line.split())
        if (not all(map(math.isfinite,(t,charge,left,guard,hp))) or not 0<=charge<=100 or
                shown not in (0,1) or not 0<=hp<=320 or left>4.8 or guard>4.3 or
                not 0<=int(total)<=2*size or not 0<=int(visible)<=2*size):
            raise ValueError("Invalid field state")
        if left>0:
            if t<33 or hp<=0 or charge>16 or highest_charge<98.5:
                raise ValueError("Unexpected cast before full charge or while down")
            if .15<left<3.8 and guard<left-.1:
                raise ValueError("Active caster missing protection")
            first = t if first is None else first
            warning += left>4
            active += left<=4
            own += int(shown)
        elif guard>0 and hp>0:
            allied += 1
        highest_charge = max(highest_charge,charge)
        peak = max(peak,int(total))
        peak_visible = max(peak_visible,int(visible))
    if t<47 or not peak:
        raise ValueError("Extended fight did not include Dawn")
    return dict(firstCast=first,warning=warning,active=active,shown=own,
                allied=allied,peak=peak,visible=peak_visible)


def status_reports(log, expected):
    rows = re.findall(r"Court status ([^\r\n]+)",log)
    if len(rows)!=expected or not rows:
        raise ValueError("Incomplete control and damage samples")
    states, hits = set(), set()
    previous = -10.
    for line in rows:
        point, sector, when, health = line.split()
        point,sector,when,health = int(point),int(sector),float(when),float(health)
        if not (0<=point<6 and 0<=sector<16 and math.isfinite(when) and 0<=health<=320):
            raise ValueError("Invalid point or direction")
        if health==320:
            if when!=-10 or sector:
                raise ValueError("Stale direction after regroup")
        elif when<0 or when<previous:
            raise ValueError("Missing or reversed hit")
        else:
            hits.add((when,sector))
        previous = when
        states.add(point)
    return dict(states=sorted(states),directions=sorted({s for _,s in hits}),hitsObserved=len(hits))


def recap_reports(log, expected, size=5):
    rows = re.findall(r"Court recap ([^\r\n]+)",log)
    if len(rows)!=expected or not rows:
        raise ValueError("Incomplete recap evidence")
    episodes = []
    down = False
    resets = 0
    for row in rows:
        hp, hits, opponents, seconds, final = row.split()
        hp, hits, opponents, seconds, final = float(hp),int(hits),int(opponents),float(seconds),float(final)
        if not (0<=hp<=320 and 0<=final<=39 and math.isfinite(seconds)):
            raise ValueError("Invalid health or loss")
        if hp>0:
            if hits or opponents or seconds:
                raise ValueError("Stale recap after regroup")
            if down:
                resets += 1
            down = False
            continue
        # Vael has 320 HP and each successful sweep deals 9.75 to 39 before clamping.
        if not (9<=hits<=33 and 1<=opponents<=size and 0<=seconds<=33 and final>0):
            raise ValueError("Invalid Vael defeat recap")
        current = dict(hits=hits,opponents=opponents,seconds=seconds,finalHp=final)
        if down and episodes[-1]!=current:
            raise ValueError("Recap changed while defeated")
        if not down:
            episodes.append(current)
        down = True
    return dict(episodes=episodes,resets=resets)


def eye_motion(lines, reference=None):
    """Isolate replay-induced displacement by subtracting the same frame's ordinary movement."""
    last = previous = None
    large = 0
    raw, shown, offsets, minimum = [], [], [], []
    if reference is not None and len(lines)!=len(reference):
        raise ValueError("Incomplete reference camera trace")
    for index,line in enumerate(lines):
        frame, *values = line.split(",")
        frame = int(frame)
        data = list(map(float,values))
        if len(data)!=9 or not all(map(math.isfinite,data)) or (last is not None and frame<=last):
            raise ValueError("Invalid owner eye sample")
        x,y,z,ex,ey,ez,*shift = data
        offset = (ex-x,ey-y,ez-z-46)
        if reference is not None:
            stamp,*values = reference[index].split(",")
            offset = tuple(map(float,values))
            if int(stamp)!=frame or len(offset)!=3 or not all(map(math.isfinite,offset)):
                raise ValueError("Unmatched reference camera trace")
        size = math.hypot(*shift)
        offsets.append(math.hypot(*offset))
        if offsets[-1] > 12.001:
            raise ValueError("Camera escaped its correction limit")
        if size>40.001:
            large += 1
            if offsets[-1]>.001:
                raise ValueError("Camera trailed a discontinuity")
        elif last is not None and frame==last+1:
            raw.append(size)
            shown.append(math.hypot(*(d+b-a for d,a,b in zip(shift,previous,offset))))
            # Given the actual preceding eye, even an instantaneous choice
            # of any new offset in the 12 cm sphere cannot cancel more.
            required = math.hypot(*(d-a for d,a in zip(shift,previous)))
            minimum.append(max(0.,required-12.))
        last, previous = frame, offset
    if len(raw)<100:
        raise ValueError("Missing owner eye samples")
    def summary(values):
        return dict(above5Cm=sum(v>5 for v in values), above10Cm=sum(v>10 for v in values),
                    maxCm=max(values), squaredCm=sum(v*v for v in values))
    return dict(intervals=len(raw),largeDiscontinuities=large,maxOffsetCm=max(offsets),
                samples=len(offsets),offsetCm=sum(offsets),offsetAbove5=sum(x>5 for x in offsets),
                changed=sum(v>.01 for v in raw),capsule=summary(raw),eye=summary(shown),
                minimumGivenPrevious=summary(minimum))


def crowding(authority):
    """Horizontal nearest-neighbor distances at each live host motion sample."""
    rows = list(authority.values())
    if not rows or not rows[0] or len({len(r) for r in rows})!=1:
        raise ValueError("Incomplete court spacing traces")
    ally, rival = [], []
    for frame in zip(*rows):
        points = [list(map(float,row.split(",")[:9])) for row in frame]
        if any(len(p)!=9 or not all(map(math.isfinite,p)) or p[1] not in (0,1) for p in points):
            raise ValueError("Invalid court point")
        if max(p[0] for p in points)-min(p[0] for p in points)>.01:
            raise ValueError("Misaligned motion samples")
        live = [p for p in points if p[8]>0]
        for p in live:
            for same,distances in ((True,ally),(False,rival)):
                near = min((math.dist(p[2:4],q[2:4]) for q in live if q is not p and
                            (q[1]==p[1])==same and abs(p[4]-q[4])<=100),default=None)
                if near is not None:
                    distances.append(near)
    def summary(values):
        if not values:
            raise ValueError("No shared live samples")
        return dict(samples=len(values),minCm=min(values),under105=sum(d<105 for d in values),
                    under130=sum(d<130 for d in values),under150=sum(d<150 for d in values),
                    within310=sum(d<=310 for d in values))
    return dict(ally=summary(ally),rival=summary(rival))


def proximity(eyes, visuals, frame_count, team_size=5, camera=False, allies=None, frame_ids=None):
    """Compare the previous frame's XY spacing to the next replay displacement."""
    start, end = (int(line.split(",",1)[0]) for line in (eyes[0],eyes[-1]))
    if frame_ids is not None:
        if (len(frame_ids)!=frame_count or not frame_ids or
                any(b!=a+1 for a,b in zip(frame_ids,frame_ids[1:]))):
            raise ValueError("Incomplete proxy frame identifiers")
        if start<frame_ids[0] or end>frame_ids[-1]:
            raise ValueError("Owner sample outside proxy frame span")
        start=frame_ids[0]
    elif end-start+1!=frame_count:
        # Historical captures lack explicit frame IDs. Never shift them to fit.
        return None
    if len(visuals)!=2*team_size-1 or any(len(v)!=frame_count for v in visuals.values()):
        return None
    if allies is not None and (not camera or len(allies)!=team_size-1 or not allies<=visuals.keys()):
        raise ValueError("Invalid camera team grouping")
    categories=("near","far") if allies is None else ("clear","ally","rival","both")
    counts = {k:dict(intervals=0,above10Cm=0) for k in categories}
    previous = None
    for line in eyes:
        frame,x,y,z,ex,ey,ez,dx,dy,dz = map(float,line.split(","))
        offset = (ex-x,ey-y,ez-z-46)
        index = int(frame)-start
        size = math.hypot(dx,dy,dz)
        if previous and index==previous[0]+1 and size<=40.001:
            mask=0
            for player,trace in visuals.items():
                px,py=map(float,trace[index-1].split(",",3)[1:3])
                distance=math.dist(previous[1],(px,py))
                if not math.isfinite(distance):
                    raise ValueError("Invalid proxy spacing")
                if (distance<135 if camera else distance<=105):
                    mask |= 1 if allies is None or player in allies else 2
            if camera:
                size = math.hypot(*(d+b-a for d,a,b in zip((dx,dy,dz),previous[2],offset)))
            key=categories[mask] if allies is not None else ("near" if mask else "far")
            bucket = counts[key]
            bucket["intervals"] += 1
            bucket["above10Cm"] += size>10
        previous = index,(x,y),offset
    return counts


def follow_changes(log):
    rows=re.findall(r"Court follow ([^\r\n]+)",log)
    if len(rows)!=1 or not re.fullmatch(r"\d+ \d+",rows[0]):
        raise ValueError("Expected one owner follow report")
    live,replay=map(int,rows[0].split())
    return dict(live=live,replay=replay)


def camera_groups(clients):
    """Count jumps and exposure separately. Never count an unaligned view as clear."""
    bins={key:dict(above10Cm=0,intervals=0) for key in ("clear","ally","rival","both","unknown")}
    explicit=aligned=0
    for c in clients.values():
        groups=c["eyeGroups135"]
        expected=dict(above10Cm=c["view"]["eye"]["above10Cm"],intervals=c["view"]["intervals"])
        if groups is None:
            groups={"unknown":expected}
        else:
            aligned+=1
            explicit+=int(c["explicitFrameIds"])
            if set(groups)!=set(bins)-{"unknown"} or any(
                    sum(g[k] for g in groups.values())!=expected[k] for k in expected):
                raise ValueError("Unmatched camera correction coverage")
        for key,row in groups.items():
            if not 0<=row["above10Cm"]<=row["intervals"]:
                raise ValueError("Invalid camera counts")
            for k in expected:
                bins[key][k]+=row[k]
    return dict(aligned=aligned,explicit=explicit,clients=len(clients),groups=bins)


def rendered_timing(log, stamps, visuals, size=5):
    for axis, pixels in (("x","1920"),("y","1080")):
        sizes = re.findall(rf'systemresolution\.res{axis}="(\d+)"',log)
        if not sizes or sizes[-1] != pixels:
            raise ValueError("Unexpected offscreen resolution")
    if ("LogRHI: Using Forced RHI: D3D11" not in log or
            "Basalt court visuals loaded" not in log or
            log.count("Vael review mesh and six clips loaded.") < 2*size or
            "Vael articulated hand ready. Bones 16" not in log):
        raise ValueError("Missing rendered court or player assets")
    if len(visuals)!=2*size-1 or any(len(trace)!=len(stamps) for trace in visuals.values()):
        raise ValueError("Incomplete proxy frame coverage")
    return tick_report(list(map(float,stamps)),30)


def meets_delivery(data):
    return data["meanHz"]>=55 and data["p99Ms"]<=35 and data["movingSeconds"]>=5


def delivery_by_origin(clients):
    # Host movement skips the client upload leg. Keep its views separate.
    remote = {str(c["id"]) for c in clients.values()}
    groups = defaultdict(list)
    for client in clients.values():
        for player, stream in client["streams"].items():
            groups["remote" if str(player) in remote else "host"].append(stream)
    return summarize_delivery(groups)


def delivery_by_fps(clients):
    caps = {str(c["id"]): c["fpsCap"] for c in clients.values()}
    groups = defaultdict(list)
    for client in clients.values():
        for player, stream in client["streams"].items():
            source = caps.get(str(player), "host")
            groups[f"{source}->{client['fpsCap']}"].append(stream)
    return summarize_delivery(groups)


def summarize_delivery(groups):
    summary = {key: dict(count=len(rows), passed=sum(map(meets_delivery,rows)),
                      medianHz=median(r["meanHz"] for r in rows),
                      worstP99Ms=max(r["p99Ms"] for r in rows),
                      longestMs=max(r["maxMs"] for r in rows),
                      above50Ms=sum(r["above50Ms"] for r in rows))
            for key, rows in groups.items()}
    for key, rows in groups.items():
        seconds = sum(r["movingSeconds"] for r in rows)
        if seconds<=0 or not math.isfinite(seconds):
            raise ValueError("Invalid movement duration")
        summary[key].update(movingSeconds=seconds,
                            gapsAbove50PerMovingMinute=60*summary[key]["above50Ms"]/seconds)
        if all("frameDelivery" in r for r in rows):
            samples = [r["frameDelivery"] for r in rows]
            summary[key].update(medianFreshHz=median(r["meanHz"] for r in samples),
                                worstFreshP99Ms=max(r["p99Ms"] for r in samples),
                                batched=sum(r["batched"] for r in samples))
            summary[key]["freshExcess35Pct"] = (100*sum(r["excess35Ms"] for r in samples)
                                                /sum(r["spanMs"] for r in samples))
    return summary


def paired_motion(clients, method="remainder"):
    # Compare the same seven remote origins at the same observer cap.
    # Exclude host and the two observers' own movement from each pair.
    origins = {c["id"] for c in clients.values()}
    result = {}
    for seat in (1,3,5,7):
        a,b = (clients[f"seat{i}"] for i in (seat,seat+1))
        if a[method]:
            a,b = b,a
        if a[method] or not b[method] or a["fpsCap"]!=b["fpsCap"]:
            raise ValueError("Unmatched visual observers")
        shared = origins-{a["id"],b["id"]}
        if len(shared)!=7:
            raise ValueError("Expected seven shared remote origins")
        row = result[f"pair{seat}"] = dict(fps=a["fpsCap"],origins=sorted(shared))
        for metric in ("mesh","stepChange","offset"):
            pairs = [(a["streams"][i]["steady"][metric]["p99Cm"],
                      b["streams"][i]["steady"][metric]["p99Cm"]) for i in shared]
            row[metric] = dict(engineCm=median(x for x,y in pairs),
                               **{method+"Cm":median(y for x,y in pairs)},
                               medianChangeCm=median(y-x for x,y in pairs),
                               lower=sum(y<x for x,y in pairs))
    return result


def model_motion(clients, observers=None, field="steady"):
    # Compare only remote-origin streams with the same upstream leg.
    ids = {str(c["id"]) for c in clients.values()}
    rows = [v[field] for name,c in clients.items()
            if observers is None or name in observers
            for k,v in c["streams"].items()
            if str(k) in ids]
    if not rows or any(r["triples"]<50 for r in rows):
        raise ValueError("Insufficient consecutive steady movement")
    return dict(streams=len(rows), frames=sum(r["frames"] for r in rows),
                triples=sum(r["triples"] for r in rows),
                medianP99Cm={k:median(r[k]["p99Cm"] for r in rows)
                             for k in ("capsule","mesh","stepChange","offset")},
                medianTrailingCm=median(r["meanTrailingCm"] for r in rows),
                meshAbove5Cm=sum(r["mesh"]["above5Cm"] for r in rows),
                maxOffsetCm=max(r["offset"]["maxCm"] for r in rows),
                longestAbove20cmMs=max(r["longestAbove20cmMs"] for r in rows))


def continuity_by_fps(clients):
    ids = {str(c["id"]) for c in clients.values()}
    summary = {}
    for fps in sorted({c["fpsCap"] for c in clients.values()}):
        names = [name for name,c in clients.items() if c["fpsCap"]==fps]
        shifts = [s["continuity"] for name in names for k,s in clients[name]["streams"].items()
                  if str(k) in ids]
        summary[fps] = dict(reference=model_motion(clients,names,"reference"),
                            adjusted=model_motion(clients,names),
                            transitions=sum(r["turns"] for r in shifts),
                            largerSteps=sum(r["largerSteps"] for r in shifts),
                            following=sum(r["following"] for r in shifts),
                            largerFollowing=sum(r["largerFollowing"] for r in shifts),
                            maxAddedStepCm=max(r["maxAddedStepCm"] for r in shifts),
                            maxShiftCm=max(r["maxShiftCm"] for r in shifts))
    return summary


def report_court(session):
    report, root = session.report, session.directory
    server_dir = session.server_dir
    def evidence(name, suffix):
        base = server_dir if name == "server" else root
        return base / f"{report[name]}.{suffix}"
    times = [float(t) for t in evidence("server","ticks").read_text().splitlines()]
    ticks = tick_report(times, 30)
    ticks["slowestWindow"] = slowest_window(times, session.host_hz)
    ticks["rolling60"] = authority_floor(times)
    report["serverPacing"] = ticks
    print("Server pacing", ticks, flush=True)
    failed = []
    server_log = (root/"server.log").read_text(encoding="utf8",errors="replace")
    finishes = finish_events(server_log) if session.require_finishes else {}
    if ("Court opposing slide active" in server_log)!=session.spacing:
        raise ValueError("Unexpected server spacing mode")
    if ("Court opposing slide active allies 1" in server_log)!=session.ally_spacing:
        raise ValueError("Unexpected ally spacing mode")
    if ("Court eased spacing active" in server_log)!=session.ease_spacing:
        raise ValueError("Unexpected server approach mode")
    if "-CourtFollow" in server_log or "Court follow " in server_log:
        raise ValueError("Client spacing prediction enabled on authority")
    if "Court sample write failed" in server_log:
        failed.append("server sample write")
    if ticks["hz"] < session.host_hz*60/64 or ticks["p99Ms"] > 20 or ticks["over50Ms"]:
        failed.append("server pacing")
    warnings = movement_warnings(root, names=set(session.full) | {"server"})
    report["movementWarnings"] = warnings
    if any(warnings.values()):
        failed.append("movement base errors")
    authority = group(evidence("server","motion"))
    size = session.team_size
    if len(authority)!=2*size:
        raise ValueError(f"Expected {2*size} server player traces, saw {len(authority)}")
    sides = {k:int(v[0].split(",")[1]) for k,v in authority.items()}
    if sorted(sides.values()) != [0]*size+[1]*size:
        raise ValueError("Unbalanced teams")
    report["crowding"] = crowding(authority)
    report["authority"] = {}
    for k, lines in authority.items():
        if any(int(line.split(",")[1]) != sides[k] for line in lines):
            raise ValueError("Seat changed while driving")
        report["authority"][k] = motion_metrics(lines, sides[k])
        report["authority"][k]["lives"] = life_times(lines)
    clients = report["clients"] = {}
    observed = set()
    movement_traces = {}
    turn_events = []
    gaps_by_origin = defaultdict(lambda: defaultdict(list))
    for name, side in session.full.items():
        if name=="server":
            continue
        (own, lines), = group(evidence(name,"motion")).items()
        if own in observed or sides.get(own)!=side:
            raise ValueError(f"Duplicate or incorrect possession for {name}")
        observed.add(own)
        stats = clients[name] = motion_metrics(lines, side)
        stats["id"] = own
        log = (root/f"{name}.log").read_text(encoding="utf8", errors="replace")
        if "Court sample write failed" in log:
            failed.append(f"{name} sample write")
        if session.require_finishes:
            stats["confirmedBlows"] = check_finishes(finishes,log,own)
        stats["serverDisplay"] = pacing_reports(log)
        stats["recaps"] = recap_reports(log,len(lines),size)
        if session.extended:
            stats["dawn"] = dawn_reports(log,len(lines),size)
        if session.require_hud or "Court status " in log:
            stats["hud"] = status_reports(log,len(lines))
            if not any(stats["hud"]["states"]):
                failed.append(f"{name} static point status")
        cap = stats["fpsCap"] = session.fps_for(name)
        expected = {"t.MaxFPS": cap, "p.NetShowCorrections": 1}
        if session.uncombined:
            expected["p.NetEnableMoveCombining"] = 0
        for key, value in expected.items():
            if f']{key} = "{value}"' not in log:
                raise ValueError(f"Missing console setting for {name} {key}")
        if session.follow:
            stats["followChanges"]=follow_changes(log)
        elif "Court follow " in log:
            raise ValueError("Unexpected client spacing prediction")
        stats["spacingActive"] = "Court opposing slide active" in log
        if ("Court eased spacing active" in log)!=session.ease_spacing:
            raise ValueError(f"Unexpected approach mode for {name}")
        if stats["spacingActive"] and not session.spacing:
            raise ValueError(f"Unexpected spacing for {name}")
        stats["remainder"] = session.uses_remainder(name)
        if ("Court proxy remainder active" in log)!=stats["remainder"]:
            raise ValueError(f"Unexpected remainder state for {name}")
        stats["centered"] = session.centered and stats["remainder"]
        if ("Court centered correction active" in log)!=stats["centered"]:
            raise ValueError(f"Unexpected centered correction for {name}")
        stats["catchup"] = session.uses_catchup(name)
        if ("Court proxy catchup active" in log)!=stats["catchup"]:
            raise ValueError(f"Unexpected catchup state for {name}")
        if ("Court proxy spring active" in log)!=session.spring:
            raise ValueError(f"Unexpected spring state for {name}")
        stats["reviewMeshLoads"] = log.count("Vael review mesh and six clips loaded.")
        for param,value in session.emulation().items():
            if not re.search(rf"LogNet: {param} set to {value}\b",log):
                raise ValueError(f"Missing network setting for {name} {param}")
        if (stats["medianPingMs"] or 0) < 2*(session.lag-session.jitter):
            raise ValueError(f"Low ping {name}")
        stats["corrections"] = correction_stats(log,wave_returns(authority[own],side))
        eye = evidence(name,"eye")
        if eye.exists():
            eyes = eye.read_text().splitlines()
            stats["view"] = eye_motion(eyes)
            if session.counters:
                stats["pushWindows"] = push_windows(log,own,eyes,cap,session.push_baseline)
            prior = evidence(name,"eye23")
            if prior.exists():
                stats["eye23"] = eye_motion(eyes,prior.read_text().splitlines())
        elif session.require_eye:
            raise ValueError(f"Missing eye trace for {name}")
        if any(stats.get(k+"BytesPerSec",{}).get("median",0)<=0 for k in ("send","receive")):
            failed.append(f"{name} traffic")
        frame_file = evidence(name,"frames")
        frames = list(map(float,frame_file.read_text().splitlines())) if frame_file.exists() else None
        views = stats["streams"] = streams(evidence(name,"updates"),sides,own,frames,movement_traces)
        visuals = group(evidence(name,"visual"))
        stats["continuity"] = session.uses_continuity(name)
        if ("Court proxy window 0.042" in log)!=bool(not session.legacy_window and stats["continuity"]):
            raise ValueError(f"Unexpected smoothing window for {name}")
        if ("Court proxy continuity active" in log)!=stats["continuity"]:
            raise ValueError(f"Unexpected continuity state for {name}")
        if stats["continuity"]:
            shifts = group(evidence(name,"shift"))
            if set(shifts)!=set(views):
                raise ValueError(f"Missing continuity traces for {name}")
        if set(visuals)!=set(views):
            raise ValueError(f"Missing proxy frames for {name}")
        if "view" in stats:
            if frames is None:
                raise ValueError("Missing client frames")
            count = len(frames)
            id_path=evidence(name,"frameids")
            frame_ids=list(map(int,id_path.read_text().splitlines())) if id_path.is_file() else None
            stats["explicitFrameIds"]=frame_ids is not None
            stats["previousSpacing"] = proximity(eyes,visuals,count,size,frame_ids=frame_ids)
            friends={p for p in visuals if sides[p]==side}
            groups=stats["eyeGroups135"]=proximity(eyes,visuals,count,size,camera=True,allies=friends,frame_ids=frame_ids)
            stats["eyeSpacing135"]=None if groups is None else dict(far=groups["clear"],near={
                k:sum(groups[label][k] for label in ("ally","rival","both")) for k in groups["clear"]})
        if frames is not None:
            stats["gameLoopHz"] = tick_report(frames,30)["hz"]
        if name == session.rendered_peer:
            if "Sweep response " in log or session.require_windup:
                response = stats["sweepResponse"] = sweep_response(log)
                print(name, "sweep feedback", response, flush=True)
                if session.require_windup and (response["windups"] != response["presses"] or
                        response["confirmed"] < 1 or response["maxPrepMs"] > 2000/cap):
                    failed.append(f"{name} sweep windup")
                # A run that acknowledges only the first of each pair cannot pass.
                if session.pairs and session.require_windup and not 19 < response["confirmed"] <= response["presses"] <= 38:
                    failed.append(f"{name} paired follow-up coverage")
            timing = stats["clientFrames"] = rendered_timing(
                log, evidence(name,"frames").read_text().splitlines(),visuals,size)
            timing["slowestWindow"] = slowest_window(frames, cap)
            print(name, "offscreen game frames", timing, flush=True)
            if (timing["hz"] < cap*.95 or
                    timing["p99Ms"] > 1500/cap or timing["over50Ms"]):
                failed.append(f"{name} client pacing")
        for player, data in views.items():
            turn_events.extend(reversals.reversals(visuals[player],shifts[player] if stats["continuity"] else None))
            data["steady"] = displacement(visuals[player])
            gap_motion(movement_traces[own,player],visuals[player],gaps_by_origin[player])
            if stats["continuity"]:
                data["reference"],data["continuity"] = continuity_reference(visuals[player],shifts[player])
            if not meets_delivery(data):
                failed.append(f"{name} sees {player}")
        print(name, "worst Hz / P99 gap ms / ping ms / peak correction cm",
              round(min(v["meanHz"] for v in views.values()),2),
              round(max(v["p99Ms"] for v in views.values()),2),
              stats["medianPingMs"], stats["corrections"]["maxCm"],flush=True)
    if session.pairs:
        report["buffered"] = buffered_sweeps(server_log,sides)
        print("Released sweep taps",report["buffered"],flush=True)
    if session.taps:
        logs = {c["id"]:(root/f"{name}.log").read_text(encoding="utf8",errors="replace")
                for name,c in clients.items()}
        if session.counters:
            report["counters"] = counter_outcomes(server_log,logs)
            print("Guard pushes",report["counters"],flush=True)
            windows = report["pushWindows"] = [w for c in clients.values() for w in c["pushWindows"]]
            print("Owner push corrections",windows,flush=True)
            if len(windows)!=report["counters"]["pairs"] or any(
                    w["peakCm"] is None or (not session.push_baseline and w["age"] is None) for w in windows):
                failed.append("incomplete owner push observations")
        report["tapComparison"] = sweep_alignment(server_log,logs,sides)
        print("Sweep comparison",report["tapComparison"],flush=True)
        if "Court incoming " in server_log:
            report["incoming"] = incoming_outcomes(server_log,logs)
            print("Defender impact states",report["incoming"],flush=True)
        if "Court outcome " in server_log:
            report["contacts"] = contact_outcomes(server_log,logs)
            print("Contact outcomes",report["contacts"],flush=True)
            if report["contacts"]["missing"]:
                failed.append("missing strike confirmation")
    if session.require_finishes:
        counts = {name:c["confirmedBlows"] for name,c in clients.items()}
        print("Confirmed final blows",counts,flush=True)
        if not any(counts.values()):
            failed.append("no remote final blows")
    if session.listen and [sides[k] for k in set(sides)-observed] != [0]:
        raise ValueError("Missing listen host")
    if session.burst:
        delays = report["burstTiming"] = burst_report(
            (root/"server.log").read_text(encoding="utf8",errors="replace"),observed)
        print("Burst delay", {k:v for k,v in delays.items() if k!="players"},flush=True)
        if not delays["nextFrame"] or delays["cancelled"]:
            failed.append("burst deferral coverage")
    if session.continuity:
        baseline = report["referenceMotion"] = model_motion(clients,field="reference")
        report["continuityByFps"] = continuity_by_fps(clients)
        print("Unadjusted model motion",baseline,flush=True)
    report["reversals"] = reversals.summary(turn_events)
    print("Reversal response",report["reversals"],flush=True)
    report["modelMotion"] = model_motion(clients)
    print("Remote model motion", report["modelMotion"],flush=True)
    if session.split_catchup or session.split_remainder or session.split_continuity:
        method = "continuity" if session.split_continuity else "remainder" if session.split_remainder else "catchup"
        # Balance both teams, hold out the rendered observer, retain all remote origins.
        groups = report["observerGroups"] = {}
        for enabled in (False,True):
            observers = sorted(k for k,v in clients.items() if k!="seat9" and v[method]==enabled)
            if len(observers)!=4 or sum(session.full[k] for k in observers)!=2:
                raise ValueError("Invalid observer assignment")
            if session.mixed_fps and sorted(clients[k]["fpsCap"] for k in observers)!=[60,120,144,240]:
                raise ValueError("Unequal observer frame caps")
            key = method if enabled else "engine"
            groups[key] = dict(observers=observers, **model_motion(clients, observers))
            print(key,groups[key],flush=True)
    if session.split_remainder or session.split_continuity:
        report["pairedMotion"] = paired_motion(clients,method)
    if session.follow:
        changes=report["followChanges"]={phase:sum(c["followChanges"][phase] for c in clients.values())
                                         for phase in ("live","replay")}
        if not all(changes.values()):
            failed.append("client follow coverage")
        print("Changed spacing steps",changes,flush=True)
    report["delivery"] = delivery_by_origin(clients)
    report["deliveryByFps"] = delivery_by_fps(clients)
    # The listen host bypasses the upload path. Compare remote origins only.
    remote = {key:v for key,v in movement_traces.items() if key[1] in observed}
    phases = defaultdict(list)
    for origin in observed:
        for phase,rows in gaps_by_origin[origin].items():
            phases[phase].extend(rows)
    report["gapMotion"] = gap_summary(phases)
    print("Remote movement after gaps",report["gapMotion"],flush=True)
    shared = report["sharedGaps"] = shared_gaps(remote)
    if shared["probes"]!=report["delivery"]["remote"]["above50Ms"]:
        raise ValueError("Inconsistent remote movement gap count")
    print("Concurrent remote gaps",shared,flush=True)
    print("Movement by origin",report["delivery"],flush=True)
    source = evidence("server","moves")
    traces = group(source)
    if set(traces) != observed:
        raise ValueError("Missing or extraneous authority move traces")
    for player, lines in traces.items():
        result = move_cadence(lines,times)
        if session.fast_replication and result.get("pawnHz")!=160:
            raise ValueError("Missing 160 Hz pawn override")
        rates = [c["streams"][player]["meanHz"] for c in clients.values() if c["id"]!=player]
        result["meanObserverHz"] = sum(rates)/len(rates)
        report["authority"][player]["cadence"] = result
    cadence = [v["cadence"] for v in report["authority"].values() if "cadence" in v]
    if any("scheduledHz" in c for c in cadence):
        if not all("scheduledHz" in c for c in cadence):
            raise ValueError("Incomplete pawn scheduling coverage")
        report["medianCadence"] = {k:median(c[k] for c in cadence)
            for k in ("processedHz","positionHz","pawnHz","scheduledHz","passesHz","meanObserverHz")}
        print("Median pawn cadence",report["medianCadence"],flush=True)
    if session.require_eye:
        report["cameraSpacing"]=camera_groups(clients)
        print("Previous camera spacing",report["cameraSpacing"],flush=True)
        views = [c["view"] for c in clients.values()]
        def total(key):
            return sum(v[key]["squaredCm"] for v in views)
        raw, shown = total("capsule"),total("eye")
        report["ownerView"] = dict(events=sum(v["changed"] for v in views),
                                   capsuleSquaredCm=raw,eyeSquaredCm=shown)
        print("Owner view",report["ownerView"],flush=True)
        if any("eye23" in c for c in clients.values()):
            def compare_eye(field):
                items = [c[field] for c in clients.values()]
                return dict(stepsOver10=sum(v["eye"]["above10Cm"] for v in items),
                            stepsOver5=sum(v["eye"]["above5Cm"] for v in items),
                            peakCm=max(v["eye"]["maxCm"] for v in items),
                            squaredCm=sum(v["eye"]["squaredCm"] for v in items),
                            offsetOver5=sum(v["offsetAbove5"] for v in items),
                            meanOffsetCm=sum(v["offsetCm"] for v in items)/sum(v["samples"] for v in items))
            paired = report["pairedEye"] = {k:compare_eye(k) for k in ("eye23","view")}
            print("Same-frame camera comparison",paired,flush=True)
        if raw<=0 or shown>=raw:
            failed.append("owner camera correction")
    if session.extended:
        fields = [v["dawn"] for v in clients.values()]
        if not all(any(v[k] for v in fields) for k in ("active","warning","shown","allied")):
            failed.append("missing local or allied Dawn coverage")
        print("Dawn casts",sum(v["firstCast"] is not None for v in fields),
              "peak fields",max(v["peak"] for v in fields),
              "peak visible",max(v["visible"] for v in fields),flush=True)
    report["pacingFailures"] = failed
    if failed:
        raise RuntimeError(f"Local regression in {len(failed)} measurements: {failed[:6]}")


class Court(Session):
    full_court = True
    motion = True

    def __init__(self, game, editor, lag, fps, project=None):
        super().__init__(game, 90, True)
        self.authority = editor
        self.listen = editor is None
        if project is not None:
            self.project = project
        self.server_dir = self.directory if self.listen else self.project.parent/"Saved"/"Smoke"/self.token
        self.server_dir.mkdir(parents=True,exist_ok=True)
        self.lag, self.client_fps = lag, fps
        self.report["authorityMode"] = "packaged listen" if self.listen else "editor dedicated"
        self.report.update(listen=self.listen, clientFpsCap=fps, requestedOneWayMs=lag)
        self.sides = {}

    mixed_fps = False

    def fps_for(self, name):
        if self.mixed_fps and name not in ("seat0",self.last_seat):
            # Seats 1-8 pair Moon and Sun. Dedicated seat 0 matches the final observer.
            return (60,120,144,240)[((int(name.removeprefix("seat"))-1)//2)%4]
        return self.client_fps

    def path(self, peer, suffix):
        if peer.pid == self.report.get("server"):
            return self.server_dir/f"{peer.pid}.{suffix}"
        return super().path(peer,suffix)

    def await_seats(self, label):
        limit = time.monotonic()+self.timeout
        while time.monotonic() < limit:
            time.sleep(.25)
            rows = self.collect()
            if seated(rows,self.sides,self.listen,self.team_size):
                self.report["phases"].append(label)
                print(label, rows["server"],flush=True)
                return rows
        raise TimeoutError(f"{label} failed {rows}")

    def encode(self):
        stem = self.directory/str(self.report[self.rendered_peer])
        stamps = list(map(float,stem.with_suffix(".film").read_text().splitlines()))
        counts = film_counts(stamps)
        raw = stem.with_suffix(".bgra")
        size = 1280*720*4
        if not 120<=len(stamps)<=900 or raw.stat().st_size!=size*len(stamps):
            raise ValueError("Invalid frame capture")
        log = (self.directory/f"{self.rendered_peer}.log").read_text(encoding="utf8", errors="replace")
        if self.uses_remainder(self.rendered_peer)!=("Court proxy remainder active" in log):
            raise ValueError("Unexpected visual filter in capture")
        if ("Court centered correction active" in log)!=self.centered:
            raise ValueError("Unexpected centered correction in capture")
        self.report["film"] = dict(source=tick_report(stamps,10),frames=sum(counts),
                                   repeated=sum(max(0,c-1) for c in counts),skipped=counts.count(0))
        command = ["ffmpeg","-loglevel","error","-n","-f","rawvideo","-pixel_format","bgra",
                   "-video_size","1280x720","-framerate","60","-i","pipe:0",
                   "-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",self.film]
        with raw.open("rb") as source, subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
            for count in counts:
                frame = source.read(size)
                for _ in range(count):
                    encoder.stdin.write(frame)
            encoder.stdin.close()
            if encoder.wait()!=0:
                raise RuntimeError("Court video encoding failed")
        verify_movie(self.film,sum(counts))
        print("Visual capture only",self.film,self.report["film"],flush=True)

    def run(self):
        try:
            if self.listen:
                self.start("server")
                self.sides["server"] = 0
            else:
                game = self.editor
                self.editor, self.packaged = self.authority, False
                self.start("server")
                self.editor, self.packaged = game, True
            self.await_seats("authority ready")
            for index in range(int(self.listen),2*self.team_size):
                name = f"seat{index}"
                self.start(name)
                self.sides[name] = index%2
                self.await_seats(f"joined {index+1}/{2*self.team_size}")
            self.full = dict(self.sides)
            for peer in self.peers.values():
                self.path(peer,"drive").touch()
            deadline = time.monotonic()+(12 if self.film else 48 if self.extended else 31)
            scores = []
            while time.monotonic()<deadline:
                time.sleep(.25)
                rows = self.collect()
                if not seated(rows,self.sides,self.listen,self.team_size):
                    raise RuntimeError(f"Lost full court: {rows}")
                scores.append(rows["server"].sun_score+rows["server"].moon_score)
            self.report["objective"] = dict(samples=len(scores), start=scores[0], end=scores[-1])
            if max(scores)-min(scores)<1:
                raise RuntimeError("No objective progress")
            for peer in self.peers.values():
                self.path(peer,"end").touch()
            time.sleep(.55)
            self.stop(self.last_seat)
            del self.sides[self.last_seat]
            self.await_seats("Moon bot replacement")
            for name in list(self.sides):
                if name!="server":
                    self.path(self.peers[name],"quit").touch()
            for name in list(self.sides):
                if name!="server":
                    peer = self.peers[name]
                    if peer.wait(timeout=40)!=0:
                        raise RuntimeError(f"{name} shutdown failed")
                    del self.peers[name], self.sides[name]
            self.await_seats("one host" if self.listen else "empty court")
            self.stop("server")
            if self.film:
                self.encode()
                self.report["result"] = "visual capture only"
                return
            if self.insights:
                for seat in ("server", self.rendered_peer):
                    trace = self.directory / (seat+".utrace")
                    if not trace.is_file() or trace.stat().st_size < 1024:
                        raise RuntimeError(f"Missing Insights trace for {seat}")
            report_court(self)
            self.report["result"] = "passed"
        except BaseException as error:
            self.report.update(result="failed",error=str(error))
            raise
        finally:
            for peer in self.peers.values():
                if peer.poll() is None:
                    self.path(peer,"quit").touch()
            for peer in self.peers.values():
                try:
                    peer.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    peer.kill()
                    peer.wait()
            (self.directory/"court.json").write_text(json.dumps(self.report,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("--server-project",type=Path,help="Compiled Fracture.uproject for the dedicated editor host")
    parser.add_argument("--editor",type=Path,help="UE editor dedicated mode, otherwise use a listen host")
    parser.add_argument("--twelve",action="store_true",help="Stress six players per team on Development build 42+")
    parser.add_argument("--dawn",action="store_true",help="Drive for 48 seconds and use naturally charged ultimates")
    parser.add_argument("--require-hud",action="store_true",help="Require Dominion and damage indicator samples")
    parser.add_argument("--require-windup",action="store_true",
                        help="Require local glove response within two frame budgets on a delayed rendered peer")
    contact = parser.add_mutually_exclusive_group()
    contact.add_argument("--capsule-only",action="store_true",help="Baseline without ground spacing")
    contact.add_argument("--ally-spacing",action="store_true",help="Force both intervals on older trial builds")
    contact.add_argument("--follow",action="store_true",help="Project moving teammates for owner spacing on clients only")
    contact.add_argument("--ease-spacing",action="store_true",help="Trial smooth approach to both spacing limits")
    contact.add_argument("--spacing",action="store_true",help="Offscreen opponent-only spacing")
    parser.add_argument("--pairs",action="store_true",help="Test tap pairs 580 ms apart")
    parser.add_argument("--push-baseline",action="store_true",help="Suppress local push prediction during --counters")
    parser.add_argument("--counters",action="store_true",help="Hold Veil on alternating teams and match owner push events")
    parser.add_argument("--taps",action="store_true",help="Match individual client sweep attempts against server damage")
    parser.add_argument("--require-finishes",action="store_true",help="Match each remote final blow to its owner and server time")
    parser.add_argument("--require-eye", action="store_true",help="Require first-person correction traces for all remote seats")
    parser.add_argument("--film",type=Path,help="Separate 720p visual run only, no timing verdict")
    parser.add_argument("--open-burst",action="store_true",help="Defer steady movement only outside close contact")
    parser.add_argument("--burst",action="store_true",help="Experimental one-tick burst deferral on the offscreen host")
    parser.add_argument("--insights",action="store_true",help="Record local CPU and frame traces for the host and rendered client")
    parser.add_argument("--render",action="store_true",help="Render the last client offscreen at 1080p D3D11")
    parser.add_argument("--mixed-fps",action="store_true",help="5v5 paired 60/120/144/240 FPS clients, remaining clients at --client-fps")
    parser.add_argument("--client-fps",type=int,choices=(60,120,144,240),default=144)
    parser.add_argument("--centered",action="store_true",
                        help="Remove persistent correction rate from --remainder or --split-remainder on build 60+")
    filters = parser.add_mutually_exclusive_group()
    filters.add_argument("--split-continuity",choices=("first","second"),
                         help="Compare 42 ms plus bounded smoothing against the default 60 ms")
    filters.add_argument("--baseline",action="store_true",help="Use the previous 60 ms engine-only window")
    filters.add_argument("--continuity",action="store_true",help="Legacy 60 ms plus bounded visual correction")
    filters.add_argument("--remainder",action="store_true",help="Bound extra mesh displacement to 0.5 cm on build 49+")
    filters.add_argument("--split-remainder",choices=("first","second"),
                         help="Apply the bounded visual correction to four balanced observers")
    filters.add_argument("--spring",action="store_true",help="Use experimental remote mesh spring on build 34+")
    filters.add_argument("--catchup",action="store_true",help="Filter small remote mesh corrections on build 41+")
    filters.add_argument("--split-catchup",choices=("first","second"),
                         help="Apply catchup to four balanced observers on a listen host")
    parser.add_argument("--fast-replication",action="store_true",help="Request 160 Hz pawn scheduling on build 33+")
    parser.add_argument("--host-hz",type=int,choices=(64,96,128),default=64,help="Server tick target for the local dedicated or listen trial")
    parser.add_argument("--lag",type=int,default=40)
    parser.add_argument("--jitter",type=int,default=0,help="Variation either way around one-way delay, ms")
    parser.add_argument("--variation",choices=("both","upload","download"),default="both",
                        help="Directions with variable latency. Other directions retain fixed lag.")
    parser.add_argument("--loss",type=int,default=0,help="Requested packet loss percent per direction")
    parser.add_argument("--uncombined",action="store_true",help="Measure the cost of sending each move separately")
    args = parser.parse_args()
    if args.split_continuity and (not args.mixed_fps or args.film or args.editor or not args.render):
        parser.error("--split-continuity requires --mixed-fps --render on a listen host and no film")
    if args.pairs and (args.taps or args.film or args.editor or args.dawn or args.twelve):
        parser.error("--pairs requires a separate packaged 5v5 test")
    if args.taps and (args.film or args.dawn or args.twelve):
        parser.error("--taps requires the 31 second 5v5 test")
    if args.open_burst:
        args.burst=True
    if args.burst and args.film:
        parser.error("--burst requires a timing run without --film")
    if args.insights and (args.film or args.editor or not args.render):
        parser.error("--insights requires a packaged --render run without --film")
    if args.film:
        if args.film.exists() or args.film.suffix.lower()!=".mp4" or not args.film.parent.is_dir():
            parser.error("Choose an unused .mp4 in an existing folder")
        if args.require_hud or args.require_eye or args.require_windup or args.require_finishes:
            parser.error("Use a separate performance run for HUD, camera, windup and final blow checks")
        if args.continuity:
            parser.error("--continuity needs a separate timing run with frame traces")
        if args.dawn or args.editor or args.twelve or args.split_catchup or args.split_remainder:
            parser.error("Film requires a short 5v5 listen run without split filters")
        if not shutil.which("ffmpeg") or shutil.disk_usage(args.game.resolve().parent).free<4_000_000_000:
            parser.error("Court footage requires ffmpeg and 4 GB of space on the game drive")
        args.client_fps = 60
        args.render = True
    if args.mixed_fps and (args.twelve or args.dawn):
        parser.error("Mixed FPS requires a 31 second 5v5 test")
    if args.centered and not (args.remainder or args.split_remainder):
        parser.error("--centered requires --remainder or --split-remainder")
    if args.split_remainder and (args.twelve or args.editor):
        parser.error("Balanced remainder groups require a 5v5 listen host")
    if args.split_catchup and args.mixed_fps:
        parser.error("Catchup groups require uniform observer frame caps")
    if args.split_catchup and args.twelve:
        parser.error("Balanced catchup groups require 5v5")
    if args.editor and args.split_catchup:
        parser.error("--split-catchup requires a packaged listen host")
    if args.dawn and args.host_hz==128:
        parser.error("48 seconds at 128 Hz exceeds the authority sample buffer")
    if args.dawn and args.client_fps>144:
        parser.error("Use at most 144 FPS for 48 seconds to fit the proxy sample buffer")
    if not 0<=args.jitter<=args.lag or not 0<=args.loss<=5:
        parser.error("Use jitter between zero and one-way delay and loss of 0 to 5 percent")
    if not args.game.is_file() or (args.editor and not args.editor.is_file()) or not 0<=args.lag<=100:
        parser.error("Check executable paths and one-way delay (0-100 ms)")
    project = args.server_project
    if project and (not args.editor or project.name.lower() != "fracture.uproject" or not project.is_file()):
        parser.error("--server-project requires --editor and an existing Fracture.uproject")
    session = Court(args.game.resolve(),args.editor.resolve() if args.editor else None,args.lag,args.client_fps,
                    project.resolve() if project else None)
    if args.film:
        session.film = args.film.resolve()
    session.team_size = session.report["teamSize"] = 6 if args.twelve else 5
    session.mixed_fps = session.report["mixedFps"] = args.mixed_fps
    session.last_seat = f"seat{2*session.team_size-1}"
    session.jitter, session.loss = args.jitter, args.loss
    session.centered = session.report["centered"] = args.centered
    session.follow = session.report["follow"] = args.follow
    session.ease_spacing = session.report["easeSpacing"] = args.ease_spacing
    session.force_spacing = args.spacing or args.ally_spacing
    session.spacing = session.report["spacing"] = not args.capsule_only
    session.ally_spacing = session.report["allySpacing"] = session.spacing and not args.spacing
    if args.counters and (not args.editor or not args.taps or args.film):
        parser.error("--counters requires dedicated --editor --taps without film")
    if args.push_baseline and not args.counters:
        parser.error("--push-baseline requires --counters")
    session.push_baseline = session.report["pushBaseline"] = args.push_baseline
    session.counters = session.report["counterTrial"] = args.counters
    session.pairs = session.report["pairs"] = args.pairs
    session.taps = session.report["taps"] = args.taps
    session.split_continuity = session.report["splitContinuity"] = args.split_continuity
    session.legacy_window = session.report["legacyWindow"] = args.continuity
    session.continuity = session.report["continuity"] = not any((
        args.baseline,args.split_continuity,args.spring,args.remainder,args.split_remainder,
        args.catchup,args.split_catchup))
    session.remainder = session.report["remainder"] = args.remainder
    session.split_remainder = session.report["splitRemainder"] = args.split_remainder
    session.split_catchup = session.report["splitCatchup"] = args.split_catchup
    session.catchup = session.report["catchup"] = args.catchup
    session.spring = session.report["spring"] = args.spring
    session.fast_replication = session.report["fastReplication"] = args.fast_replication
    session.host_hz = session.report["hostHz"] = args.host_hz
    session.extended = session.report["extended"] = args.dawn
    if args.require_windup and not args.render:
        parser.error("--require-windup needs --render")
    session.open_burst = session.report["openBurst"] = args.open_burst
    session.burst = session.report["burst"] = args.burst
    session.insights = session.report["insights"] = args.insights
    session.require_windup = args.require_windup
    session.require_hud = args.require_hud
    session.require_finishes = session.report["requireFinishes"] = args.require_finishes
    session.require_eye = args.require_eye
    session.rendered_peer = session.report["renderedPeer"] = session.last_seat if args.render else None
    session.variation = args.variation
    session.uncombined = args.uncombined
    session.report["uncombined"] = args.uncombined
    session.report["emulation"] = session.emulation()
    session.run()
