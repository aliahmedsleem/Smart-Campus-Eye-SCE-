"""Pure numerical verification helpers; no identity database."""
import math

def cosine_similarity(a, b):
    if len(a) != len(b) or not len(a):
        raise ValueError("Embedding dimensions must match")
    a, b = tuple(map(float, a)), tuple(map(float, b))
    if not all(math.isfinite(x) for x in (*a, *b)):
        raise ValueError("Non-finite embedding")
    na, nb = math.hypot(*a), math.hypot(*b)
    if not na or not nb or not math.isfinite(na) or not math.isfinite(nb):
        raise ValueError("Invalid embedding norm")
    return max(-1.0, min(1.0, math.fsum((x/na)*(y/nb) for x,y in zip(a,b))))

def error_rates(genuine, impostor, threshold):
    genuine, impostor = tuple(genuine), tuple(impostor)
    if not genuine or not impostor:
        raise ValueError("Both score groups required")
    if not all(math.isfinite(x) and -1 <= x <= 1 for x in (*genuine,*impostor,threshold)):
        raise ValueError("Invalid cosine score")
    return {
        "far": sum(x >= threshold for x in impostor)/len(impostor),
        "frr": sum(x < threshold for x in genuine)/len(genuine),
        "genuine_count": len(genuine),
        "impostor_count": len(impostor),
    }
