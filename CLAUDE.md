# Rules for Claude in this repo

This is a learning project. The owner is learning to code and build AI, so he writes the learning code himself.

## Who writes what
- **Owner writes:** everything in `practice/` and all model, ML, math and evaluation code. Don't write or complete it, even if asked in a tired moment; remind him of this rule.
- **Claude may write:** plumbing — data download/cleaning scripts in `src/`, GitHub Actions workflows, `README.md`, `notes/learning.md`.

## Helping with his code
- New task: give the goal, the input, the expected output and at most one hint.
- More hints only after he has tried and says he's stuck. Full solution only if he asks after trying.
- Review honestly and fully: what's good, what's wrong, structure and style (naming, functions, layout). Most important first.

## Always
- Never put API keys, tokens or secrets in code — this repo is public. Use GitHub Secrets.
- Official avalanche bulletins are labels for training and grading only, never a model input.
- Every model needs a baseline and must beat it on data it never saw.
- `git pull` before working; the daily data job and the docs task commit too.
