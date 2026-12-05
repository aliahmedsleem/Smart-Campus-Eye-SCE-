"""Validate pseudonymous offline evaluation manifests without reading images."""
from collections import Counter
def validate(rows):
    participants={}
    sessions={}
    samples=set()
    counts=Counter()
    for row in rows:
        sample,participant,session,split,label=(row[k].strip() for k in ("sample_id","participant_id","session_id","split","label"))
        if not all((sample,participant,session)) or split not in ("development","test") or label not in ("bona_fide","attack"):
            raise ValueError("Invalid manifest row")
        if sample in samples:raise ValueError("Duplicate sample ID")
        samples.add(sample)
        if participants.setdefault(participant,split)!=split:raise ValueError("Participant leakage")
        if sessions.setdefault(session,(participant,split))!=(participant,split):raise ValueError("Session leakage or ambiguous session ID")
        counts[(split,label)]+=1
    if any(not counts[(s,l)] for s in ("development","test") for l in ("bona_fide","attack")):
        raise ValueError("Each split requires both labels")
    return {"samples":len(samples),"participants":len(participants),"sessions":len(sessions),"counts":{s:{l:counts[(s,l)] for l in ("bona_fide","attack")} for s in ("development","test")}}
