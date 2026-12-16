"""Cohen's kappa between two raters' class labels. Usage: python agreement.py a.csv b.csv"""
import csv, sys, collections, json
def load(p): return {r["id"].strip(): r["class"].strip().lower() for r in csv.DictReader(open(p))}
a, b = load(sys.argv[1]), load(sys.argv[2])
ids = sorted(set(a) & set(b)); n = len(ids)
po = sum(a[i] == b[i] for i in ids) / n
ca, cb = collections.Counter(a[i] for i in ids), collections.Counter(b[i] for i in ids)
pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
print(json.dumps({"n": n, "missing": sorted(set(a) ^ set(b)), "observed_agreement": round(po, 3), "kappa": round(kappa, 3), "rater_a": dict(ca), "rater_b": dict(cb),
                  "disagreements": [[i, a[i], b[i]] for i in ids if a[i] != b[i]]}, indent=1))
