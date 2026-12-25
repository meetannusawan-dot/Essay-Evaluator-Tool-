# Dated lab notebook

**Nov 30, 2026.** Joined late. Started reading list.

**Dec 1, 2026.** Week 2 Part 2: graded my 3 essays with 3 prompt versions (10 runs). Failure: the simple prompt gave the same essay an A then a B for Use of AI. Failure: Prompt 3 split Essay 3's question into 2 parts instead of 3.

**Dec 16, 2026.** Week 3: Creativity/Novelty prompts v1-v4. Failure: first v3 run had only one comparison essay, novelty inflated to A. Built grader app over 5 iterations. Failure: Creativity collapsed to F for 13 of 15 essays (strict pass/fail rules).

**Dec 2x, 2026.** Human scores arrived. Agreement low: Following Instructions QWK 0.04 (word-count penalty), Creativity -0.01, Novelty 0.35 (best).

**Dec 26, 2026.** Final tool: moved to an anchored 1-5 scale to match humans, softened length penalty, replaced creativity pass/fail with anchors, added fact-check by web search, three runs per essay, evidence verified by code, abstain rules, verified counterfactuals. Deployed to Vercel (essay-evaluator-tool.vercel.app). Fixed: Vercel ran the local server file instead of the site; Google retired gemini-2.5-flash, so I moved to gemini-3.5-flash with fallback to flash-lite; 504 timeouts, so I lowered the model's thinking and ran the three markings at the same time.

**Dec 26, 2026, 02:35.** Wrote my predictions (docs/predictions.md) before the full run.

**Dec 26, 2026, ~02:35-02:49.** First class run (v1.0) stopped after 6 of 12 teacher-scored essays: Google's free tier allows 15 requests a minute. The web fact check failed on 5 of 6. Results on 6 essays: Follow QWK 0.00, Factual 0.00 (AI gave 5 to everything), Creativity 0.20 (all within 1 point), Novelty 0.19 (AI far too harsh, mean 2.0 vs teachers 3.5). The counterfactual study file came out empty because it stopped silently on the first error.

**Dec 26, 2026.** Fixes: pacing at 12 requests a minute with automatic waiting; class marking resumes where it stopped; counterfactual study now skips failed essays instead of stopping. Rubric v1.1: refined the Follow, Factual and Novelty anchors based on what v1.0 got wrong (details in docs/rubric.md). Next: full run with v1.1.
