#!/usr/bin/env python3
"""Read or update factory/board.json; the orchestrator's only way to write the board.

  python3 board.py <job-id> key=value ...    update one job
  python3 board.py --show                    print every job as a table
  python3 board.py --help                    print this text

Run from anywhere in the checkout that holds the job files (the main checkout; in `session`
mode, the session's checkout): the board is `<git top level>/factory/board.json`, so a call from
a job or round folder writes the same board. A missing job is created at stage `grill`. Values
parse as JSON when they can (`round=2`, `gate=null`, `issue=675`), else stay strings
(`stage=review`, `head=4c1e9a2f`).

  reviewers=security,code   the job's review axes (set once, when the job opens)
  reviews.<axis>=PASS       sets one review chip
  newround=<N>              moves the open round's reviews, head and gate into history (when a
                            round is open), then opens round N: one `pending` chip per reviewer,
                            gate null
  target=spec/f012-export   the branch the job merges into (absent: the default branch)
  gateScope=narrow          full (default) or narrow, for tickets of a spec-gated run

Stamps `updated` (UTC) and prints the job's stage, round, chips and gate.
"""
import datetime
import json
import os
import subprocess
import sys


def board_path():
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                             text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        sys.exit("board.py: not inside a git checkout")
    return os.path.join(top, "factory", "board.json")


PATH = board_path()
DEFAULT_REVIEWERS = ["security", "ux", "ui", "code"]


def load():
    try:
        with open(PATH) as f:
            return json.load(f)
    except FileNotFoundError:
        return {"jobs": []}


def show(board):
    if not board["jobs"]:
        print("No jobs on the board.")
        return
    rows = [("id", "stage", "rnd", "reviews", "gate", "issue", "note")]
    for j in board["jobs"]:
        chips = " ".join(f"{k}:{v}" for k, v in (j.get("reviews") or {}).items())
        rows.append((j["id"], j["stage"], str(j.get("round", 0)), chips or "-",
                     str(j.get("gate") or "-"), f"#{j['issue']}" if j.get("issue") else "-",
                     j.get("reason") or j.get("merge") or ""))
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    for r in rows:
        print("  ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip())


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    if argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    board = load()
    if argv[1] == "--show":
        show(board)
        return
    job_id = argv[1]
    if job_id.startswith("-"):
        sys.exit(f"unknown option {job_id}; a job id never starts with '-'\n{__doc__}")
    job = next((j for j in board["jobs"] if j["id"] == job_id), None)
    if job is None:
        job = {"id": job_id, "title": None, "source": None, "branch": "feature/" + job_id,
               "checkout": None, "issue": None, "builder": None, "stage": "grill", "round": 0,
               "reworks": 0, "base": None, "head": None, "reviewers": DEFAULT_REVIEWERS,
               "gate": None, "history": [], "decision": None, "reason": None, "merge": None}
        board["jobs"].append(job)
    for arg in argv[2:]:
        key, sep, value = arg.partition("=")
        if not sep:
            sys.exit(f"not key=value: {arg}")
        if key == "reviewers":
            job["reviewers"] = [r.strip() for r in value.split(",") if r.strip()]
            continue
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            pass
        if key.startswith("reviews."):
            job.setdefault("reviews", {})[key[len("reviews."):]] = value
        elif key == "newround":
            if "reviews" in job and job["round"] > 0:
                job["history"].append({"round": job["round"], "head": job["head"],
                                       "reviews": job["reviews"], "gate": job["gate"]})
            job["round"] = value
            job["reviews"] = {r: "pending" for r in job.get("reviewers") or DEFAULT_REVIEWERS}
            job["gate"] = None
        else:
            job[key] = value
    job["updated"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w") as f:
        json.dump(board, f, indent=2)
        f.write("\n")
    print(job_id, job["stage"], job["round"], job.get("reviews"), job["gate"])


if __name__ == "__main__":
    main(sys.argv)
