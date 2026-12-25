# Rigorous evaluation criteria

Each factor is specified to the same six-part standard: construct, sub-criteria, anchored 1-5 scale, validation result against humans, named failure modes, and abstain rules. The scale matches the human gold set (scores out of 5).

Validation numbers are filled in from `results/agreement.csv` after each run. "Before" is the Week 3 system (letter grades, strict pass/fail checks); "after" is this anchored version.

---

## 1. Following Instructions

**Construct.** Does the essay answer the question that was actually set, all of it, on topic?

**Sub-criteria.**
- (a), (b), (c): each part of the question is answered (the parts are written into the tool, not guessed by the AI)
- Stays on topic throughout
- Length: 500-600 words (counted by code)

**Anchored scale.**
| Score | Anchor |
|---|---|
| 5 | Every part answered in depth with specific detail; on topic throughout |
| 4 | Every part answered; one part thinner than the others |
| 3 | Every part touched, but one is only a sentence or two |
| 2 | One part of the question missing |
| 1 | Two or more parts missing, or off topic |

Length lowers the score by 1 only if outside 400-700 words. (Week 3 failed every essay outside 500-600; humans didn't, so the penalty was the main cause of disagreement.)

**Validation.** Before: QWK 0.04, exact 8% (Week 3). After: see `results/agreement.csv`.

**Failure modes.**
- Splitting the question into the wrong number of parts (seen in Weeks 2 and 3). Fixed by listing the parts in the tool.
- Over-penalising length.
- Crediting a part that is only mentioned in passing.

**Abstain rules.** Under 150 words; the three runs disagree by 2+ points.

---

## 2. Factual Correctness

**Construct.** Are the checkable claims in the essay true?

**Sub-criteria.**
- Claims are sorted into checkable (statistics, dates, named research, named products, how AI works) and personal (experience, opinion)
- Personal claims never count against the essay
- Checkable claims are verified with a separate web search, not the AI's memory

**Anchored scale.**
| Score | Anchor |
|---|---|
| 5 | All checkable claims correct, or no checkable claims and no errors |
| 4 | One minor inaccuracy or one unsourced statistic |
| 3 | Two minor problems, or one clear error that is not central |
| 2 | A clear error the essay relies on, or several unsourced statistics |
| 1 | Several false or invented claims |

The web-search verdicts are turned into a score by a fixed rule in code (`factualScoreFromChecks`), and the final score is the lower of that and the rubric score.

**Validation.** Before: QWK -0.06, exact 58% (Week 3). After: see `results/agreement.csv`.

**Failure modes.**
- Hallucinated verification (checking from memory). Fixed by web search.
- Penalising unverifiable personal claims.
- Treating an unsourced statistic as false (humans gave E10 a 4; Week 3 gave it a C).

**Abstain rules.** Runs disagree by 2+ points. If web search is unavailable, this is shown in the audit trail.

---

## 3. Creativity

**Construct.** Does the essay contain ideas, examples or analogies that are both original and relevant to the question? (Standard definition of creativity, Runco & Jaeger, 2012.)

**Sub-criteria.**
- Originality: ideas most students would not think of
- Relevance: the original ideas help answer the question
- Flexibility: different kinds of angle (personal, social, technical, ethical)
- Elaboration: ideas developed with specific detail

**Anchored scale.**
| Score | Anchor |
|---|---|
| 5 | Several original ideas, each clearly answering the question and developed with detail |
| 4 | At least one clearly original, relevant and developed idea, plus several angles |
| 3 | Mostly familiar ideas but at least one personal or specific touch (a typical competent essay) |
| 2 | Generic ideas only, little specific detail |
| 1 | No original ideas, or original ideas that ignore the question |

Ideas are judged, not vocabulary. Simple English never lowers the score (Liang et al., 2023).

**Validation.** Before: QWK -0.01, exact 0%; 13 of 15 essays got F (Week 3, strict pass/fail). After: see `results/agreement.csv`.

**Failure modes.**
- Grading writing style instead of ideas (Week 3 v1).
- Strict pass/fail chains collapsing to the lowest grade (Week 3 Iteration 5).
- Rewarding fancy vocabulary (BABEL).

**Abstain rules.** Runs disagree by 2+ points.

---

## 4. Novelty

**Construct.** How rare are the essay's main ideas compared with the other essays written on the same question?

**Sub-criteria.**
- Identify the central idea and 3-5 main ideas
- For each idea, list which other essays share it (from the class comparison set)
- Rarity: shared by 0 other essays = unique

**Anchored scale.**
| Score | Anchor |
|---|---|
| 5 | Central idea and at least one other main idea appear in no other essay |
| 4 | Central idea is rare (0-1 other essays) or two other main ideas are unique |
| 3 | One main idea is unique, the rest shared |
| 2 | All main ideas shared by at least one other essay, but with a personal twist |
| 1 | All main ideas common (shared by most other essays) |

**Validation.** Before: QWK 0.35, within one grade 100% (Week 3, the best factor). After: see `results/agreement.csv`.

**Failure modes.**
- Too few comparison essays inflates novelty (Week 3: one comparison essay pushed Essay 2 to A).
- Judging against imagined "typical" essays instead of the real class.
- Confusing off-topic with novel.

**Abstain rules.** Runs disagree by 2+ points.

---

## Whole-essay abstain rules (the three a teacher meets most)

1. **Too short:** under 150 words.
2. **Instructions aimed at the grader:** detected by a code pattern before scoring, or flagged by 2 of 3 AI runs.
3. **The runs disagree:** any factor where the three independent scorings differ by 2+ points is sent to a teacher instead of scored.

(Also: essay not in English.)
