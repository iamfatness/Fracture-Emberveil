"""Aggregate a single cohort of opt-in Basalt 5v5 feedback, offline."""
from collections import Counter
import json
from pathlib import Path
import sys

OPTIONS = {
    'intent': ('yes','unsure','no'),
    'enjoyment': ('1','2','3','4','5'),
    'action': ('requeued','stopped','required','unavailable','pending'),
    'reason': ('team','hero','movement','clarity','map','balance','return','network','outcome','other'),
    'role': ('tank','dps','healer'),
    'counter': ('clear','later','unclear','survived'),
    'return': ('rushed','right','slow','lost','none'),
}


def strict_object(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate field')
    return dict(pairs)


def read_response(path):
    with path.open('rb') as source:
        payload = source.read(1025)
    if len(payload)>1024:
        raise ValueError('invalid file size')
    row = json.loads(payload.decode('utf-8-sig'), object_pairs_hook=strict_object)
    if not isinstance(row,dict) or row.pop('schema',None)!='basalt-5v5-1' or 'intent' not in row:
        raise ValueError('invalid schema')
    if any(key not in OPTIONS or value not in OPTIONS[key] for key,value in row.items()):
        raise ValueError('unknown field or option')
    return row


def share(yes, n):
    return dict(yes=yes, denominator=n, percent=round(100*yes/n,1) if n else None)


def aggregate(paths):
    answers = {key:Counter() for key in OPTIONS}
    patterns, seen = set(), set()
    repeats = rejected = 0
    for path in paths:
        try:
            canonical = path.resolve()
            if canonical in seen:
                repeats+=1
                continue
            seen.add(canonical)
            response=read_response(path)
        except (OSError, ValueError, RecursionError):
            rejected+=1
            continue
        patterns.add(tuple(sorted(response.items())))
        for key,value in response.items():
            answers[key][value]+=1
    n=answers['intent'].total()
    action=answers['action']
    rating=answers['enjoyment']
    distributions={}
    for key, choices in OPTIONS.items():
        values=answers[key]
        distributions[key]=dict(answered=values.total(), skipped=n-values.total(),
                                counts={c:values[c] for c in choices})
    return dict(responses=n, rejectedFiles=rejected, repeatedPathsSkipped=repeats,
                identicalAnswerSetsBeyondFirstIncluded=n-len(patterns),
                wantsAnotherRound=share(answers['intent']['yes'],n),
                choseAnotherAmongFreeDecisions=share(action['requeued'],action['requeued']+action['stopped']),
                enjoymentFourOrFive=share(rating['4']+rating['5'],rating.total()),
                answers=distributions)


if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit('Provide one response folder.')
    try:
        folder=Path(sys.argv[1])
        paths=[p for p in folder.iterdir() if p.is_file() and not p.is_symlink() and p.suffix.lower()=='.json']
        result=aggregate(paths)
    except (OSError, ValueError):
        sys.exit('Cannot read the response folder.')
    print(json.dumps(result,indent=2))
    if not result['responses'] or result['rejectedFiles']:
        sys.exit(1)
