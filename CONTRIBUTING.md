# Simple development workflow

Keep `main` as the working baseline. Use one short-lived branch per change,
then merge through a pull request after the checks pass.

## Start a change

Finish or commit existing work before switching branches. From a clean checkout:

```powershell
git switch main
git pull --ff-only
git switch -c codex/describe-your-change
```

## Check and commit

Run the same checks as GitHub Actions:

```powershell
python -S -m unittest -v test_g213 test_genesis
git diff --check
git diff
git status --short
git add path/to/changed-file.py
git commit -m "Describe the change"
git push -u origin HEAD
```

Replace the example path with the files you intend to include. Stage research
evidence deliberately, and run the experiment-specific tests when changing an
experiment. Do not regenerate historical evidence just to make CI pass.

## Review and merge

1. Open a pull request on GitHub from your branch into `main`.
2. Describe the change and the checks you ran.
3. Wait for **CI / Python checks** to pass and review the diff.
4. Squash and merge, then delete the branch on GitHub.
5. Locally, return to `main` and run `git pull --ff-only`.

No separate development or release branches are needed.

## Automated checks

`.github/workflows/ci.yml` runs on pushes and pull requests targeting `main`.
It uses Python 3.14 on Linux and runs the 17 documented core and G-213 tests
using only the standard library. It can also be started manually from GitHub's
Actions tab once the workflow is on `main`.

This is a small baseline, not the full historical research suite. When adopting
a newer experiment as the baseline, update the test command in the workflow,
this guide, and the README together. G-214 work in progress is not included yet.

The workflow checks changes; it does not deploy or merge them. Waiting for green
checks is a team convention here, not an enforced branch protection setting.
