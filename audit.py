#!/usr/bin/env python3
"""What does a stranger see on your GitHub? Audit the public face of an account.

For every PUBLIC, non-fork, non-archived, non-empty repo: description, README, license and
last push — the four things a visitor reads before deciding whether to open the code.
The only credential is the GitHub CLI (`gh`), already logged in.

    python3 audit.py --user LuisHerreraG
    python3 audit.py --user LuisHerreraG --json
"""
from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timedelta, timezone

FIELDS = "name,isFork,isArchived,isEmpty,description,licenseInfo,pushedAt,visibility"
THIN_README = 300  # bytes: below this a README is a title, not a file


def gh(*args: str) -> str:
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"gh {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout


def readme_bytes(owner: str, repo: str) -> int | None:
    """Bytes in the README GitHub resolves for HEAD (any name or case), or None if there is none."""
    out = subprocess.run(
        ["gh", "api", f"repos/{owner}/{repo}/readme", "--jq", ".size"],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        return None
    try:
        return int(out.stdout.strip())
    except ValueError:
        return None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--user", required=True, help="GitHub login")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of the table")
    ap.add_argument("--stale-days", type=int, default=365, help="a push older than this is stale")
    args = ap.parse_args()

    repos = json.loads(gh("repo", "list", args.user, "--limit", "200", "--json", FIELDS))
    public = [r for r in repos if r.get("visibility") == "PUBLIC"]
    audit = [r for r in public
             if not r.get("isFork") and not r.get("isArchived") and not r.get("isEmpty")]

    rows = []
    for r in sorted(audit, key=lambda x: x.get("pushedAt") or "", reverse=True):
        name = r["name"]
        rows.append({
            "repo": name,
            "description": (r.get("description") or "").strip(),
            "readme": readme_bytes(args.user, name),
            "license": (r.get("licenseInfo") or {}).get("key"),
            "pushed": (r.get("pushedAt") or "")[:10],
        })

    cutoff = (datetime.now(timezone.utc) - timedelta(days=args.stale_days)).strftime("%Y-%m-%d")
    summary = {
        "total": len(repos),
        "public": len(public),
        "forks": sum(1 for r in public if r.get("isFork")),
        "empty": sum(1 for r in public if r.get("isEmpty")),
        "audited": len(rows),
        "no_description": sum(1 for r in rows if not r["description"]),
        "no_readme": sum(1 for r in rows if r["readme"] is None),
        "thin_readme": sum(1 for r in rows if r["readme"] is not None and r["readme"] < THIN_README),
        "no_license": sum(1 for r in rows if not r["license"]),
        "stale": sum(1 for r in rows if r["pushed"] < cutoff),
    }

    if args.json:
        print(json.dumps({"user": args.user, "summary": summary, "repos": rows}, indent=2))
        return

    print(f"repos: {summary['total']} · public: {summary['public']} · forks: {summary['forks']} "
          f"· empty: {summary['empty']} · audited: {summary['audited']}")
    print()
    print(f"{'repo':30} {'description':>11} {'readme':>9} {'license':>8}  {'pushed'}")
    print("-" * 72)
    for row in rows:
        desc = "yes" if row["description"] else "NO"
        readme = f"{row['readme']} B" if row["readme"] is not None else "NO"
        lic = row["license"] or "NO"
        print(f"{row['repo'][:30]:30} {desc:>11} {readme:>9} {lic:>8}  {row['pushed']}")
    print()
    n = summary["audited"]
    print(f"no description: {summary['no_description']}/{n} · no README: {summary['no_readme']}/{n} · "
          f"README under {THIN_README} B: {summary['thin_readme']}/{n} · no license: {summary['no_license']}/{n} · "
          f"no push in {args.stale_days} days: {summary['stale']}/{n}")


if __name__ == "__main__":
    main()
