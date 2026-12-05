"""Offline presentation attack detection evaluation; not a PAD detector."""
from collections import defaultdict
from math import isfinite

def evaluate(rows, threshold):
    if not isfinite(threshold) or not 0<=threshold<=1:
        raise ValueError("Threshold must be between zero and one")
    groups=defaultdict(list)
    genuine=[]
    for label,kind,score in rows:
        if not isfinite(score) or not 0<=score<=1:
            raise ValueError("Scores must be finite probabilities in [0,1]")
        if label=="bona_fide":
            genuine.append(score<threshold)
        elif label=="attack" and kind.strip():
            groups[kind].append(score>=threshold)
        else:
            raise ValueError("Invalid label or missing attack type")
    if not genuine or not groups:
        raise ValueError("Both bona fide and attack samples are required")
    attacks={k:{"samples":len(v),"apcer":sum(v)/len(v)} for k,v in sorted(groups.items())}
    return {"threshold":threshold,"bona_fide_samples":len(genuine),"bpcer":sum(genuine)/len(genuine),"attack_types":attacks,"worst_apcer":max(v["apcer"] for v in attacks.values()),"pooled_apcer":sum(sum(v) for v in groups.values())/sum(len(v) for v in groups.values())}
