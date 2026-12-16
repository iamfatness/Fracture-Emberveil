"""Offline, one-round analysis of consented 5v5 online client exports."""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

from replay import PLANS
from report import metric

ROLES = ('Tank', 'DPS', 'Healer')
TEAMS = ('West', 'East')
GAP = 30  # Half a second at 60 Hz.


class TraceError(ValueError):
    pass


def require(valid, message):
    if not valid:
        raise TraceError(message)


def integer(value, limit):
    return type(value) is int and 0 <= value < limit


def read_trace(record):
    require(record['n'] == 5 and record.get('online') is True, 'expected online 5v5')
    slot, frames = record['localSlot'], record['frames']
    require(integer(slot, 10) and len(frames) >= 2, 'invalid slot or too few frames')
    plans = tuple(record['plans'])
    radius = record['radius']
    require(type(record['forge']) is bool and 0 < radius < 20 and
            len(plans) == 2 and all(integer(v, 3) for v in plans), 'invalid map or plans')
    previous = -1
    snapshots = {}
    for frame in frames:
        tick = frame['tick']
        require(integer(tick, 1000000) and tick >= previous and
                abs(frame['time'] - tick / 60) < .007, 'invalid tick or server time')
        previous = tick
        players = frame['players']
        require(len(players) == 10 and players[slot]['human'] is True and
                players[slot]['h'] == frames[0]['players'][slot]['h'], 'local controller changed')
        for i, p in enumerate(players):
            require(p['t'] == i % 2 and integer(p['h'], 9) and
                    p['h'] % 3 == (0, 1, 2, 1, 2)[i // 2] and
                    type(p['dead']) is bool and type(p['human']) is bool and
                    math.isfinite(p['x']) and math.isfinite(p['y']) and
                    integer(p['ko'], 100000) and integer(p['heal'], 10000000), 'invalid player')
        require(len(frame['count']) == 2 and all(integer(v,6) for v in frame['count']), 'invalid occupancy')
        score = frame['score']
        require(len(score) == 2 and all(integer(v, 101) for v in score), 'invalid score')
        # All replicated state is common. Echo delay and interactions belong to a client.
        state = {key: frame[key] for key in ('score', 'players', 'zone', 'count')}
        ack = frame.get('ackMs')
        require(ack is None or integer(ack, 1000000), 'invalid acknowledgement')
        sample = (state, ack, frame.get('interactions'))
        require(tick not in snapshots or snapshots[tick] == sample, 'conflicting repeated tick')
        snapshots[tick] = sample
    require(len(snapshots) >= 2, 'too few unique frames')
    return (record['version'], record['forge'], radius, plans), slot, snapshots


def merge(records, confirmed=False):
    require(len(records) >= 2, 'supply at least two online exports')
    identity = records[0].get('roundId')
    require(identity is None or (isinstance(identity, str) and re.fullmatch(
        r'[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}', identity)),
        'invalid round identifier')
    require(all(r.get('roundId') == identity for r in records), 'round identifiers disagree')
    timeline, local, spans = {}, {}, []
    counts = Counter()
    metadata = None
    for record in records:
        header, slot, trace = read_trace(record)
        if metadata is None:
            metadata = header
        require(header == metadata, 'build, arena, radius or plans disagree')
        counts['rawFrames'] += len(record['frames'])
        counts['withinExportDuplicates'] += len(record['frames']) - len(trace)
        spans.append(set(trace))
        for tick, (state, ack, interactions) in trace.items():
            if tick in timeline:
                require(timeline[tick] == state, f'conflicting world state at tick {tick}')
                counts['sharedFrames'] += 1
            timeline[tick] = state
            key = tick, slot
            if key in local:
                require(local[key] == (ack, interactions), f'conflicting local sample at tick {tick}')
                counts['duplicateLocalSamples'] += 1
            local[key] = ack, interactions

    require(len({s for _, s in local}) >= 2, 'need two different local slots')
    # Trace overlap is transitive. Unknown round identity cannot be inferred from the clock alone.
    linked = set(spans[0])
    for _ in spans:
        for span in spans:
            if len(span & linked) >= 2:
                linked.update(span)
    exact = len(linked) == len(timeline)
    if not exact:
        require(identity or confirmed, 'insufficient matching ticks, confirm one round before using --same-round')
        end = -1
        for start, stop in sorted((min(s), max(s)) for s in spans):
            require(end == -1 or start < end, 'non-overlapping traces')
            end = max(end, stop)
    ticks = sorted(timeline)
    for a, b in zip(ticks, ticks[1:]):
        first, second = timeline[a], timeline[b]
        require(max(first['score']) < 100 and
                all(x <= y for x, y in zip(first['score'], second['score'])) and
                all(p['ko'] <= q['ko'] and p['heal'] <= q['heal']
                    for p, q in zip(first['players'], second['players'])),
                f'inconsistent score or cumulative counters at tick {b}')
    return metadata, timeline, local, exact, counts


def seconds(ticks):
    return round(ticks / 60, 3)


def participation(team, role, timeline, ticks, local, radius):
    # A slot is a server seat, not a persistent person.
    slots = [i for i,p in enumerate(timeline[ticks[0]]['players'])
             if p['t'] == team and (role is None or p['h'] % 3 == role)]
    exported = {s for _,s in local if s in slots}
    acks = [ack for (_,s),(ack,_) in local.items() if s in slots and ack]
    human = alive = point = deaths = missed = 0
    returns, respawns = [], []
    duration = 0
    for a, b in zip(ticks, ticks[1:]):
        if b-a > GAP:
            continue
        duration += b-a
        for i in slots:
            p = timeline[a]['players'][i]
            if not p['human']:
                continue
            human += b-a
            if not p['dead']:
                alive += b-a
                if math.hypot(p['x'], p['y']) < radius:
                    point += b-a
    for i in slots:
        fallen = None
        for a, b in zip(ticks, ticks[1:]):
            p, q = timeline[a]['players'][i], timeline[b]['players'][i]
            if b-a > GAP or not (p['human'] and q['human']) or p['h'] != q['h']:
                fallen = None
                continue
            if q['dead'] and not p['dead']:
                deaths += 1
                missed += int(fallen is not None)
                fallen = b
            if fallen is not None and not q['dead']:
                if p['dead']:
                    respawns.append(seconds(b-fallen))
                if math.hypot(q['x'], q['y']) < radius:
                    returns.append(seconds(b-fallen))
                    fallen = None
    return dict(slots=len(slots), exportingSlots=len(exported), humanSlotSeconds=seconds(human),
                botSlotSeconds=seconds(len(slots)*duration-human), aliveHumanSeconds=seconds(alive),
                onPointHumanSeconds=seconds(point), humanDeaths=deaths, missedReturns=missed,
                censoredReturns=deaths-missed-len(returns), deathToRingSeconds=metric(returns),
                respawnSeconds=metric(respawns), sampledAckMs=metric(acks))


def regroup(team, timeline, ticks):
    # Team objective state includes bots. Entry with three already dead has no known start.
    active = None
    prior = None
    breaks = 0
    recoveries = []
    for tick in ticks:
        state = timeline[tick]
        down = sum(p['dead'] for p in state['players'] if p['t'] == team)
        if prior is None or tick-prior > GAP:
            active = None
        elif active is None and previous_down < 3 <= down:
            active = tick
            breaks += 1
        if active is not None and state['count'][team] >= 3:
            recoveries.append(seconds(tick-active))
            active = None
        prior, previous_down = tick, down
    return dict(breaks=breaks, censored=breaks-len(recoveries), seconds=metric(recoveries))


def analyze(records, confirmed=False):
    metadata, timeline, local, exact, counts = merge(records, confirmed)
    _, forge, radius, plans = metadata
    ticks = sorted(timeline)
    gaps = [b-a for a,b in zip(ticks,ticks[1:]) if b-a > GAP]
    span = ticks[-1]-ticks[0]
    score = timeline[ticks[-1]]['score']
    result = dict(exports=len(records), alignment='round ID' if records[0].get('roundId') else ('matching ticks' if exact else 'operator confirmed'),
                  arena='Foundry' if forge else 'Basalt', firstSecond=seconds(ticks[0]),
                  lastSecond=seconds(ticks[-1]), observedSeconds=seconds(span-sum(gaps)),
                  skippedSeconds=seconds(sum(gaps)), gaps=len(gaps), finalObservedScore=score,
                  completed=max(score)==100, uniqueTicks=len(ticks), uniqueSlotSamples=len(local),
                  rawFrames=counts['rawFrames'], sharedFrames=counts['sharedFrames'],
                  withinExportDuplicates=counts['withinExportDuplicates'],
                  duplicateLocalSamples=counts['duplicateLocalSamples'], teams={})
    for i,name in enumerate(TEAMS):
        team = participation(i,None,timeline,ticks,local,radius)
        team['plan'] = PLANS[plans[i]]
        team['regroupIncludingBots'] = regroup(i,timeline,ticks)
        team['roles'] = {r:participation(i,k,timeline,ticks,local,radius) for k,r in enumerate(ROLES)}
        result['teams'][name] = team
    return result


if __name__ == '__main__':
    args = sys.argv[1:]
    confirmed = '--same-round' in args
    try:
        records = [json.loads(Path(p).read_text(encoding='utf-8-sig'))
                   for p in args if p != '--same-round']
        print(json.dumps(analyze(records,confirmed),indent=2,allow_nan=False))
    except TraceError as error:
        sys.exit(str(error))
    except (OSError, KeyError, TypeError, IndexError, OverflowError, RecursionError,
            ValueError, AttributeError):
        sys.exit('Could not read a valid 5v5 replay. Check each export locally.')
