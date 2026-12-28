# Course deliverables (AutoSE, CS6.403)

Everything handed in for the course, moved here from the repository root on 2026-12-28. The research code, data,
logs and results stay at the top level; these documents describe them.

| Path | What it is |
|---|---|
| [`MidReport.pdf`](MidReport.pdf) | mid-submission progress report (PDF as submitted) |
| [`report/progress_report.pdf`](report/progress_report.pdf) | progress report (source: `report/progress_report.tex`) |
| [`report/final_report.pdf`](report/final_report.pdf) | final report (source: `report/final_report.tex`, style in `report/style.tex`) |
| [`Prove_Less_Repair_Better_Report.pdf`](Prove_Less_Repair_Better_Report.pdf) | plain-language project report ("Prove less, repair better") |
| [`PIG_Study_Guide.pdf`](PIG_Study_Guide.pdf) | viva study guide |
| [`paper/main.pdf`](paper/main.pdf) | course paper; `paper/main_acm.pdf` is the ACM-format version |
| [`presentation/`](presentation) | slide decks (`PIG_Deck`, `PIG_Final_Deck`, PDF and PPTX) |
| [`demo/PIG_Demo.mp4`](demo/PIG_Demo.mp4) | three-minute demo video |

Building: `cd paper && latexmk -pdf main.tex` and `cd report && latexmk -pdf final_report.tex`. The paper's tables
come from `results/` through `paper/make_results.py`. Older documents (for example `prereg/deviations.md`) refer to
these files by their former top-level paths `paper/`, `report/`, `presentation/` and `demo/`.
