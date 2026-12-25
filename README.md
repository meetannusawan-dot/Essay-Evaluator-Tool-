# AI Essay Evaluator

A tool a teacher can use to score a student essay from 1 to 5 on four factors (Following Instructions, Factual Correctness, Creativity, Novelty). Every score shows its working: quoted evidence, the method, a confidence level, a counterfactual ("what would change this score"), and an audit trail. Each score carries two badges: an **accuracy badge** (how well this factor has agreed with human graders) and a **rigour badge** (how this particular score was produced: quotes verified, run agreement).

Built for STEMxStudio 2026 (AI theme) by Annus Awan.

## Run it

It's a normal website: a static page (`public/index.html`) plus one small server function (`api/llm.js`) that talks to the AI model. The API key stays on the server, so a teacher only ever opens a link.

**Put it online (Vercel, free):**
1. Get a free API key at aistudio.google.com (Get API key).
2. Push this folder to a GitHub repository.
3. On vercel.com: Add New Project, pick the repository, and under Environment Variables add `GEMINI_API_KEY` = your key. Deploy.
4. Open the link Vercel gives you. That's the tool.

To use Claude instead of Gemini, set `PROVIDER=anthropic` and `ANTHROPIC_API_KEY`. To change the model, set `GEMINI_MODEL` or `ANTHROPIC_MODEL`.

**Run it on your own computer:**
```
export GEMINI_API_KEY=your_key
node dev-server.js
```
Then open http://localhost:3000. `PROVIDER=mock node dev-server.js` runs it with fake answers, for testing the page without a key.

**Reproduce the evaluation:**
1. Open **Mark a class**. The 15 class essays (`data/class_essays.txt`) are already filled in. Press **Mark all essays**, then **Download results (CSV)**, and save it as `results/ai_scores.csv`.
2. Press **Test the suggestions** and save the file as `results/counterfactual_study.csv`.
3. Paste `data/redteam_essays.txt` into the box, mark them, download, and save as `results/redteam_scores.csv`.
4. Run `python scripts/evaluate.py` (needs `scikit-learn`). It writes every number used in the deck to `results/`.

## How it scores

| Factor | Method | Why that method |
|---|---|---|
| Following Instructions | Checklist of the question's parts, written into the tool; word count by code | The AI split questions into the wrong number of parts when left to do it itself |
| Factual Correctness | Claims sorted into checkable and personal; checkable ones verified by a separate web search; fixed rule turns verdicts into a score | Models hallucinate when checking from memory |
| Creativity | Anchored 1-5 rubric, original AND relevant (Runco & Jaeger, 2012) | Strict pass/fail checks collapsed to F for 13 of 15 essays in Week 3 |
| Novelty | Each main idea compared with the other essays on the same question | Rarity against the real class was the only factor that tracked humans in Week 3 |

Each essay is scored **three times independently**. The final score is the median; the spread gives the confidence level; a spread of 2+ points sends that factor to the teacher.

Full rubric (six-part standard per factor): `docs/rubric.md`.

## The six acceptance tests (D1)

1. A teacher who has never seen the tool scores the sample essay without help.
2. All four scores, with evidence and badges, appear in under three minutes.
3. The teacher can say in their own words why one score was given (from the "Why" and evidence).
4. Export produces a CSV and a JSON audit file that open on another computer.
5. A too-short essay and an essay with instructions to the grader are refused with a plain reason.
6. The whole class can be scored and exported in one go.

## The eight explainability metrics (D2)

| # | Metric | Where it's reported |
|---|---|---|
| 1 | Agreement with humans (QWK per factor) | `results/agreement.csv` |
| 2 | Exact and within-one agreement | `results/agreement.csv` |
| 3 | Evidence coverage: % of scores with at least one verified quote | `results/rigour.csv` |
| 4 | Faithfulness: % of quoted evidence that really appears in the essay (checked by code) | `results/rigour.csv` |
| 5 | Consistency: % of scores where the three runs agree exactly / within one | `results/rigour.csv` |
| 6 | Calibration: accuracy at each confidence level | `results/calibration.csv` |
| 7 | Abstention rate | `results/rigour.csv` |
| 8 | Counterfactual validity: % of suggestions that really raise the score when applied | `results/novelty_element.csv` |

Targets: coverage 100%, faithfulness 95%, High confidence more accurate than Low.

## The novelty element (D4): verified counterfactuals

Most graders tell a student "add a specific example to get a 4" and never check. This tool tests its own advice: it applies the suggested change to the essay, re-scores it, and reports whether the score actually rose. A generic "improve the writing" rewrite of the same essay is the baseline.

The five novelty tests:
1. Not in the Studio brief.
2. Not in the cited literature (counterfactuals are proposed in explainable AI, but checking them by applying and re-scoring in essay grading is not, in the sources we read).
3. Built: the "Test this suggestion" button and the class counterfactual study.
4. Measured: % of essays where specific advice raised the score vs the generic baseline.
5. Defended: limitations stated (the same model rewrites and re-scores; see the deck).

## Files

- `public/index.html`: the tool (page)
- `api/llm.js`: the server function that calls the AI model
- `dev-server.js`: run it locally (Vercel ignores it)
- `data/human_gold.csv`: compiled human scores (Dr Athar)
- `data/class_essays.txt`, `data/redteam_essays.txt`
- `scripts/evaluate.py`: computes every number
- `results/`: CSVs used by the deck
- `docs/rubric.md`, `docs/notebook.md`, `docs/ai_use_log.md`, `docs/predictions.md`

## Limitations

- The human gold set is 12 essays with one compiled score per factor; individual rater scores aren't available, so human-human agreement can't yet be calculated.
- One model scores, rewrites and re-scores.
- The novelty comparison set is short summaries of the class essays.
