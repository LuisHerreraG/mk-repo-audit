# mk-repo-audit

What does a stranger see on your GitHub?

This asks GitHub for every public repo of an account and lists the four things a visitor reads
before deciding whether to open the code: **description, README, license, last push**. Forks,
archived and empty repos are counted but not audited — a fork is someone else's work.

The only credential is the GitHub CLI (`gh`), already logged in.

## Measured on @LuisHerreraG, 2026-12-28

**39 repos, 20 public — 3 are forks, 1 is empty → 16 audited.**

| of the 16 public own repos | count |
|---|---:|
| no description | 2 |
| README under 300 bytes | **8** |
| no license | **11** |
| no push in 365 days | **10** |

Raw output: [`results-2026-12-28.txt`](results-2026-12-28.txt). The run happened before this
repo existed, so it audits 16; run now it audits 17 (this one has description, README and
license).

```
mk-reasoning-budget    yes    2768 B   mit  2026-12-24
mk-feed                yes    9983 B   mit  2026-10-29
mk-rag-lab             yes    9651 B   mit  2026-10-28
...
qwen-qlora-test        yes       0 B    NO  2026-01-31
...
DissolutionFrenzy      yes    1358 B    NO  2024-11-01
```

## Run it

```bash
gh auth login                      # once
python3 audit.py --user LuisHerreraG
python3 audit.py --user LuisHerreraG --json
```

`--stale-days` changes the cutoff (default 365). Exit code is 0: the audit reports, it does not
gate anything.

## What I took away

1. **A public profile is not a portfolio.** 16 repos, and in 10 of them nobody has touched the
   code in a year. What a visitor sees first is not the code either: it is four fields.
2. **Half the READMEs are a title.** 8 of 16 are under 300 bytes — enough to exist, not enough
   to say what the repo does or how to run it.
3. **Only 5 of 16** have a README over 300 bytes and a license. Those five are the ones anyone
   could actually use.
4. The number that surprised me is the license: **11 without one means "all rights reserved"**
   by default — you can read the code, you cannot legally use it.
5. The forks count on your profile even though they are not yours. 3 of 20.

## Files

- `audit.py` — the script (stdlib + `gh`).
- `results-2026-12-28.txt` — the raw run behind the numbers above.
- `LICENSE` — MIT.
