# Release readiness

Checked on 24 December 2026.

| Item | State | Evidence |
|---|---|---|
| Runs from the documented steps | Done | `pip install -e .` then `python examples/demo.py`, also run in CI |
| Works after a normal `pip install .`, outside the repository | Done | Broken until 24 December: the datasheet limits were left out of the package. Now a CI step |
| Tests pass on Python 3.10 and 3.13 | Run in CI on each push | `.github/workflows/tests.yml` |
| Static analysis | Done | `ruff check .`, in CI |
| Solver checked against a second simulator | Done | `benchmarks/spice/result.json`, small version in CI |
| Demonstration | Done | `examples/demo.py`, recording in `docs/img/demo.gif` |
| Benchmarks can be run again | Done | `benchmarks/README.md` |
| Security of input handling | Reviewed | Trust boundary in `ARCHITECTURE.md` |
| Known vulnerabilities in dependencies | None in what the tool needs to run | `pip-audit`. Pillow 13.0.0, used only to draw the recording, has CVE-2026-137940 with no fixed version; it needs a crafted image and a function not used here |
| Documentation | Done | README, architecture, bring-up plan, audit, claims |
| License | **Missing: Jay to choose** | Without one, others may read the code but not reuse it |
| Claude review pass evaluated | **Not done** | Needs an API key with credit. Not claimed anywhere |
| Warning verdicts checked by a person | **Not done** | `INTERVIEW_GUIDE.md`, exercise 4 |
| False alarms low enough for daily use | **No** | 240 warnings on 42 boards, and about two thirds of a small sample looked false |
| Version tag and release notes | **Not done** | After the license |

**Verdict.** Ready to show as a portfolio project. Not ready to block a team's builds: use `--fail-on error` only after
looking at what it reports on your own boards.
