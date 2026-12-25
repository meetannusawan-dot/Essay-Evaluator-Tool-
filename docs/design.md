# Design notes

## Idea
The tool should feel like a teacher's marked exercise book, not a generic AI app. The essay sits on ruled paper with a red margin line. Each of the four areas has its own highlighter colour, and the evidence for each mark is highlighted on the essay. Short notes are written in red pen in the margin beside each highlight ("task", "fact", "own idea", "new"), and the total is circled at the top of the page.

## Design skills used (downloaded from GitHub, 26 Dec 2026)
| Skill | Repo | What I took from it |
|---|---|---|
| frontend-design | anthropics/skills | Ground the look in the subject (an exercise book); spend boldness in one place (the red-pen marks) |
| ui-ux-pro-max | nextlevelbuilder/ui-ux-pro-max-skill | Atkinson Hyperlegible for education/academic use; 44px touch targets; 4.5:1 contrast |
| impeccable | pbakaus/impeccable | "Operate" mode: a tool should disappear into the task. Fixed type scale (ratio 1.2), restrained colour, no side-stripe borders, no unicode icons, no boxes inside boxes, self-hosted fonts |
| taste-skill | Leonxlnx/taste-skill | No eyebrow labels, badges, card trios or glow; take colour from the material (paper, ink, highlighters) |
| hallmark | Nutlope/hallmark | Slop-test gates: one containment layer, spacing tokens, no tracked-caps labels, no pure #fff/#000 |
| web-interface-guidelines | vercel-labs/web-interface-guidelines | Skip link, tabs kept in the URL (#one, #class, #trust), "…" in loading text, tabular numbers, visible focus, reduced motion respected |
| emil-design-eng | emilkowalski/skill | Buttons press to 0.97 scale; ease-out under 300ms; tabular numbers so marks don't jitter |

## Tokens
- Colours: desk #dde3ea, paper #fbfcfd, ink #1b2230, soft text #526073, ruled line #d5dfeb, red pen #c22f37, highlighters #fff07a / #b9efc6 / #ffc8dc / #bfe2ff
- Type: Atkinson Hyperlegible (interface), Source Serif 4 (essay), Caveat (handwritten marks only). Sizes 13 / 14 / 16 / 19 / 23 / 28 px
- Spacing: 4, 8, 12, 16, 24, 32, 48, 64 px

## Layout
- Mark one essay: essay page (7 columns) beside the marking sheet (5 columns). The sheet stays in view while you scroll, and its score strip stays at the top of the sheet. Clicking a mark, a margin note, a highlight or a quote links the essay and the sheet together.
- Mark a class: the essays (left) beside the mark book table (right).
- How reliable is it: agreement bars against the 0.70 target, beside the full marking scheme.
- Below 1000px everything stacks into one column; on phones the margin narrows and the menu scrolls sideways.
