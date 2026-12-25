"""Turn a run's audit-trail JSON into the CSVs the deck cites.
Usage: python scripts/analyse_run.py results/run1_v1.0_partial_audit.json v1.0
"""
import json, csv, sys, os
from sklearn.metrics import cohen_kappa_score
src, tag = sys.argv[1], sys.argv[2]
out = os.path.dirname(src)
F = ["follow", "factual", "creativity", "novelty"]
runs = json.load(open(src))
gold = {r["essay"]: r for r in csv.DictReader(open("data/human_gold.csv"))}
rows = [r for r in runs if r["id"] in gold and not r["res"].get("abstain")]

def w(name, head, data):
    with open(os.path.join(out, f"{name}_{tag}.csv"), "w", newline="") as f:
        x = csv.writer(f); x.writerow(head); x.writerows(data)

# 1. agreement with teachers (all essays, abstained marks included at their median)
ag = []
for k in F:
    h = [int(gold[r["id"]][k]) for r in rows]; a = [r["res"]["factors"][k]["score"] for r in rows]
    n = len(h)
    ag.append([k, n, round(cohen_kappa_score(h, a, weights="quadratic", labels=[1,2,3,4,5]), 2),
               sum(x == y for x, y in zip(h, a)), sum(abs(x - y) <= 1 for x, y in zip(h, a)),
               round(sum(h)/n, 2), round(sum(a)/n, 2), 0.70, "not available (compiled scores only)"])
w("agreement", ["factor","essays","qwk_tool_vs_teachers","exact_matches","within_1","mean_teachers","mean_tool","target_qwk","qwk_human_vs_human"], ag)

# 2. rigour: coverage, faithfulness, consistency, abstain rate
rg = []
for k in F:
    fs = [r["res"]["factors"][k] for r in rows]
    quotes = [e for f in fs for e in f["evidence"]]
    rg.append([k, len(fs),
               sum(1 for f in fs if f["verified"] > 0), len(fs),
               sum(e["real"] for e in quotes), len(quotes),
               sum(f["spread"] == 0 for f in fs), sum(f["spread"] <= 1 for f in fs),
               sum(1 for f in fs if f["abstain"])])
w("rigour", ["factor","marks","marks_with_verified_quote","marks_total","quotes_found_in_essay","quotes_total","runs_identical","runs_within_1","handed_back"], rg)

# 3. calibration: does stated confidence match agreement with teachers?
cal = {}
for r in rows:
    for k in F:
        f = r["res"]["factors"][k]; h = int(gold[r["id"]][k])
        c = cal.setdefault(f["confidence"], [0, 0, 0]); c[0] += 1; c[1] += f["score"] == h; c[2] += abs(f["score"] - h) <= 1
w("calibration", ["confidence","marks","exact_match_with_teachers","within_1_of_teachers"], [[k, *cal[k]] for k in ["High","Medium","Low"] if k in cal])

# 4. abstention curve: hand back marks whose 3 runs spread by >= t; agreement on what's kept
cur = []
for t in [1, 2, 3]:
    kept = [(r, k) for r in rows for k in F if r["res"]["factors"][k]["spread"] < t]
    tot = len(rows) * len(F)
    ex = sum(r["res"]["factors"][k]["score"] == int(gold[r["id"]][k]) for r, k in kept)
    w1 = sum(abs(r["res"]["factors"][k]["score"] - int(gold[r["id"]][k])) <= 1 for r, k in kept)
    cur.append([f"spread >= {t}", tot - len(kept), tot, len(kept), ex, w1])
w("abstention_curve", ["hand_back_rule","handed_back","marks_total","kept","kept_exact_match","kept_within_1"], cur)

# 5. fact check status
w("factcheck_status", ["essay","web_fact_check"], [[r["id"], "failed: " + (r["res"]["audit"]["fact_check"] or {}).get("error","")[:40] if (r["res"]["audit"]["fact_check"] or {}).get("error") else ("ran" if r["res"]["audit"]["fact_check"] else "no checkable claims")] for r in rows])
print("wrote CSVs for", [r["id"] for r in rows])
