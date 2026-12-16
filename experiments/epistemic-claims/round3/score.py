"""Score round 3. Usage: python score.py a.json b.json > agreement.json"""
import json, sys
A = {r["id"]: r for r in json.load(open(sys.argv[1]))}; B = {r["id"]: r for r in json.load(open(sys.argv[2]))}
ids = sorted(A); assert ids == sorted(B), "raters covered different strings"
cs = lambda r: {c["class"].strip().lower() for c in r["claims"]}
jac = lambda x, y: len(x & y) / len(x | y) if x | y else 1.0
pairs = [(cs(A[i]), cs(B[i])) for i in ids]
def kappa(c):
    a = [c in x for x, _ in pairs]; b = [c in y for _, y in pairs]; n = len(a)
    po = sum(p == q for p, q in zip(a, b)) / n; pa, pb = sum(a) / n, sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    return {"kappa": None if pe == 1 else round((po - pe) / (1 - pe), 3), "raw_agreement": round(po, 3), "count_a": sum(a), "count_b": sum(b)}
classes = sorted(set().union(*[x | y for x, y in pairs]))
qual = {c: kappa(c) for c in classes if max(sum(c in x for x, _ in pairs), sum(c in y for _, y in pairs)) >= 5}
mean = lambda v: round(sum(v) / len(v), 3)
out = {"n": len(ids), "mean_jaccard": mean([jac(x, y) for x, y in pairs]),
       "baseline_editorial_jaccard": {"a": mean([jac(x, {"editorial"}) for x, _ in pairs]), "b": mean([jac(y, {"editorial"}) for _, y in pairs])},
       "per_class": qual, "mean_abs_claim_count_diff": mean([abs(len(A[i]["claims"]) - len(B[i]["claims"])) for i in ids]),
       "claims_total": {"a": sum(len(A[i]["claims"]) for i in ids), "b": sum(len(B[i]["claims"]) for i in ids)},
       "disagreements": [[i, sorted(x), sorted(y)] for i, (x, y) in zip(ids, pairs) if x != y]}
ok_k = all(v["kappa"] is not None and v["kappa"] >= 0.6 or v["kappa"] is None and v["raw_agreement"] == 1.0 for v in qual.values())
out["acceptance"] = {"mean_jaccard_ge_0.80": out["mean_jaccard"] >= 0.8, "qualifying_kappa_ge_0.60": ok_k,
                     "beats_trivial_baseline": out["mean_jaccard"] > max(out["baseline_editorial_jaccard"].values())}
print(json.dumps(out, indent=1))
