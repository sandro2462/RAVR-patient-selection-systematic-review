"""Compare two JSON result files; numbers equal within a tolerance. Usage: compare_json.py A.json B.json [tol]"""
import json, sys
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-6
def diff(x, y, p=""):
    out = []
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y), key=str):
            out += diff(x[k], y[k], p + "/" + str(k)) if k in x and k in y else [p + "/" + str(k) + " (only in one file)"]
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (u, v) in enumerate(zip(x, y)): out += diff(u, v, p + "[%d]" % i)
    elif isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
        if abs(x - y) > tol * max(1.0, abs(y)): out.append(p)
    elif x != y: out.append(p)
    return out
d = diff(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])))
print("SAME within %g" % tol if not d else "DIFFERENT at %d places: %s" % (len(d), d[:5]))
sys.exit(1 if d else 0)
