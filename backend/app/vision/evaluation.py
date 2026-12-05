"""Offline evaluation of labeled similarity scores; no image or identity processing."""
import math

def evaluate(genuine, impostor, threshold):
    genuine=list(genuine)
    impostor=list(impostor)
    if not genuine or not impostor:
        raise ValueError("Both score groups are required")
    if not all(math.isfinite(x) and -1<=x<=1 for x in genuine+impostor):
        raise ValueError("Scores must be finite cosine similarities")
    if not math.isfinite(threshold):
        raise ValueError("Threshold must be finite")
    fa=sum(x>=threshold for x in impostor)
    fr=sum(x<threshold for x in genuine)
    return {"threshold":threshold,"far":fa/len(impostor),"frr":fr/len(genuine),"false_accepts":fa,"false_rejects":fr,"genuine_count":len(genuine),"impostor_count":len(impostor)}

def sweep(genuine, impostor):
    genuine=list(genuine)
    impostor=list(impostor)
    evaluate(genuine,impostor,0)
    thresholds=sorted(set(genuine+impostor+[math.nextafter(max(genuine+impostor),math.inf)]))
    from bisect import bisect_left
    g=sorted(genuine)
    i=sorted(impostor)
    rows=[]
    for t in thresholds:
        far=(len(i)-bisect_left(i,t))/len(i)
        frr=bisect_left(g,t)/len(g)
        rows.append({"threshold":t,"far":far,"frr":frr})
    best=min(rows,key=lambda r:(abs(r["far"]-r["frr"]),r["far"]+r["frr"]))
    return {"curve":rows,"approximate_eer":(best["far"]+best["frr"])/2,"eer_operating_point":best}
