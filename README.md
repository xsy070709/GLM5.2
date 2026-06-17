# GLM-5.2 Arena Leaderboard Report

This repository contains a LaTeX report analyzing GLM-5.2 rankings across Arena.ai leaderboard sections, with preserved screenshots, downloaded images, raw page captures, and structured ranking summaries.

## Main artifact

- `GLM5.2_Arena_Leaderboard_Report.pdf`: compiled Chinese report
- `report.tex`: LaTeX source

## Evidence

- `data/`: raw Arena page captures, corrected CSV/JSON summaries, and official Hugging Face GLM-5.2 release metadata
- `screenshots/`: Arena leaderboard screenshots for GLM-5.2 ranking evidence
- `figures/`: generated charts and downloaded images
- `scripts/`: data collection, asset generation, and screenshot scripts

## Rebuild

Compile with XeLaTeX:

```powershell
xelatex -interaction=nonstopmode -halt-on-error -output-directory=build report.tex
xelatex -interaction=nonstopmode -halt-on-error -output-directory=build report.tex
```

The report uses official Hugging Face `zai-org/GLM-5.2` release information for license and model basics, and Arena.ai leaderboard pages for ranking data.
