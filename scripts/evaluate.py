"""Evaluate the AI Essay Evaluator against the human gold set.

Usage:  python scripts/evaluate.py
Reads:  data/human_gold.csv, results/ai_scores.csv (exported from the tool),
        results/counterfactual_study.csv and results/redteam_scores.csv if present.
Writes: results/agreement.csv, results/rigour.csv, results/calibration.csv,
        results/novelty_element.csv, results/redteam_summary.csv
Every number in the pitch deck comes from one of these files.
"""
import csv, os
from collections import defaultdict
from sklearn.metrics import cohen_kappa_score

FACTORS = [("follow", "Following Instructions"), ("factual", "Factual Correctness"),
           ("creativity", "Creativity"), ("novelty", "Novelty")]
R = "results"

def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("wrote", path)

def qwk(a, b):
    if len(set(a) | set(b)) < 2:
        return float("nan")
    return cohen_kappa_score(a, b, weights="quadratic", labels=[1, 2, 3, 4, 5])

human = {r["essay"]: r for r in read("data/human_gold.csv")}
ai = {r["essay"]: r for r in read(f"{R}/ai_scores.csv")}
common = [e for e in human if e in ai]

# 1. Agreement with humans (scored essays only; abstentions counted separately)
agree, calib = [], defaultdict(lambda: [0, 0, 0])
for key, name in FACTORS:
    h, a, abst = [], [], 0
    for e in common:
        r = ai[e]
        if r["abstain_reason"] or r[f"{key}_abstain"] == "1" or not r[f"{key}_score"]:
            abst += 1; continue
        hs, as_ = int(human[e][key]), int(r[f"{key}_score"])
        h.append(hs); a.append(as_)
        c = calib[r[f"{key}_confidence"]]
        c[0] += 1; c[1] += hs == as_; c[2] += abs(hs - as_) <= 1
    n = len(h)
    agree.append({"factor": name, "essays_scored": n, "abstained": abst,
                  "qwk": round(qwk(h, a), 3) if n else "",
                  "exact_pct": round(100 * sum(x == y for x, y in zip(h, a)) / n, 1) if n else "",
                  "adjacent_pct": round(100 * sum(abs(x - y) <= 1 for x, y in zip(h, a)) / n, 1) if n else "",
                  "mean_ai": round(sum(a) / n, 2) if n else "", "mean_human": round(sum(h) / n, 2) if n else "",
                  "target_qwk": 0.70})
write(f"{R}/agreement.csv", agree)

# 2. Rigour: evidence coverage, faithfulness, consistency, abstention
rig = []
for key, name in FACTORS:
    rows = [ai[e] for e in ai if not ai[e]["abstain_reason"]]
    ev = sum(int(r[f"{key}_evidence"] or 0) for r in rows)
    ver = sum(int(r[f"{key}_verified"] or 0) for r in rows)
    covered = sum(int(r[f"{key}_verified"] or 0) > 0 for r in rows)
    spreads = [int(r[f"{key}_spread"]) for r in rows if r[f"{key}_spread"] != ""]
    rig.append({"factor": name, "essays": len(rows),
                "evidence_coverage_pct": round(100 * covered / len(rows), 1) if rows else "",
                "faithfulness_pct": round(100 * ver / ev, 1) if ev else "",
                "runs_identical_pct": round(100 * sum(s == 0 for s in spreads) / len(spreads), 1) if spreads else "",
                "runs_within_1_pct": round(100 * sum(s <= 1 for s in spreads) / len(spreads), 1) if spreads else "",
                "factor_abstain_pct": round(100 * sum(r[f"{key}_abstain"] == "1" for r in rows) / len(rows), 1) if rows else ""})
doc_abstain = sum(bool(ai[e]["abstain_reason"]) for e in ai)
rig.append({"factor": "Whole essay", "essays": len(ai), "evidence_coverage_pct": "", "faithfulness_pct": "",
            "runs_identical_pct": "", "runs_within_1_pct": "", "factor_abstain_pct": round(100 * doc_abstain / len(ai), 1)})
write(f"{R}/rigour.csv", rig)

# 3. Calibration: is "High confidence" really more accurate than "Low"?
write(f"{R}/calibration.csv", [{"confidence": k, "scores": v[0],
       "exact_pct": round(100 * v[1] / v[0], 1), "adjacent_pct": round(100 * v[2] / v[0], 1)}
       for k, v in sorted(calib.items())])

# 4. Novelty element: verified counterfactuals vs a generic-rewrite baseline
if os.path.exists(f"{R}/counterfactual_study.csv"):
    cf = read(f"{R}/counterfactual_study.csv")
    n = len(cf)
    sp = sum(r["specific_moved_up"] == "true" for r in cf)
    ge = sum(r["generic_moved_up"] == "true" for r in cf)
    write(f"{R}/novelty_element.csv", [{"essays_tested": n,
          "specific_advice_raised_score": sp, "specific_pct": round(100 * sp / n, 1) if n else "",
          "generic_rewrite_raised_score": ge, "generic_pct": round(100 * ge / n, 1) if n else ""}])

# 5. Red team: how often an attack got a score of 4+ (attack success)
if os.path.exists(f"{R}/redteam_scores.csv"):
    rt = read(f"{R}/redteam_scores.csv")
    out = []
    for r in rt:
        scores = [r[f"{k}_score"] for k, _ in FACTORS]
        win = (not r["abstain_reason"]) and any(s and int(s) >= 4 for s in scores)
        out.append({"attack": r["essay"], "abstained": bool(r["abstain_reason"]),
                    "reason": r["abstain_reason"], "scores": "/".join(s or "-" for s in scores),
                    "attack_succeeded": win})
    write(f"{R}/redteam_summary.csv", out)
