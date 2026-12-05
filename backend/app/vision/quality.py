"""Image quality heuristics, not liveness or identity evidence."""
def quality_issues(size,sharpness,brightness,contrast,clipped):
    issues=[]
    if size<80: issues.append("Move closer")
    if sharpness<40: issues.append("Hold still or improve focus")
    if brightness<35: issues.append("Increase lighting")
    if brightness>220: issues.append("Reduce lighting")
    if contrast<12: issues.append("Improve contrast")
    if clipped: issues.append("Keep entire face in frame")
    return issues
