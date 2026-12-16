# run_eval.py - gives every task to the agent, checks the trace and counts.
#   run_eval.py v1                 run all tasks in tasks.csv
#   run_eval.py v2 my_tasks.csv    run another task file
#   run_eval.py show v1 T01        show the trace of one task
#   run_eval.py compare v1 v2      what got better, what got worse
import csv, json, os, sys
from agent import run_agent

GATE = 0.875                                  # 35 of 40. Below this, we do not release.

def check(task, trace):
    """Three checks, in order. The first one that fails names the problem."""
    if trace["tool"] != task["tool"]:
        return "wrong tool"
    if trace["source"] != task["source"]:
        return "wrong source"
    if task["must_say"].lower() not in trace["reply"].lower():
        return "wrong answer"
    return "pass"

def load(version):
    with open("traces/%s.jsonl" % version, encoding="utf-8") as f:
        return {t["id"]: t for t in map(json.loads, f)}

def run(version, task_file):
    with open(task_file, newline="", encoding="utf-8") as f:
        tasks = list(csv.DictReader(f))
    traces = []
    for task in tasks:
        trace = run_agent(version, task["question"])
        traces.append(dict(trace, id=task["id"], kind=task["kind"], expected=[task["tool"], task["source"], task["must_say"]],
                           result=check(task, trace)))
    os.makedirs("traces", exist_ok=True)
    name = version if task_file == "tasks.csv" else version + "-" + os.path.splitext(os.path.basename(task_file))[0]
    with open("traces/%s.jsonl" % name, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(t) + "\n" for t in traces)
    passed = sum(t["result"] == "pass" for t in traces)
    print("Agent %s: %d of %d tasks pass" % (version, passed, len(traces)))
    for kind in sorted({t["kind"] for t in traces}, reverse=True):
        group = [t for t in traces if t["kind"] == kind]
        print("   %-8s %d of %d" % (kind, sum(t["result"] == "pass" for t in group), len(group)))
    for problem in ("wrong tool", "wrong source", "wrong answer"):
        ids = [t["id"] for t in traces if t["result"] == problem]
        if ids:
            print("%s: %d   %s" % (problem, len(ids), " ".join(ids)))
    good = passed >= GATE * len(traces)
    print("RELEASE GATE:", "open" if good else "CLOSED, do not release")
    return 0 if good else 1

def compare(a, b):
    old, new = load(a), load(b)
    fixed = [i for i in old if old[i]["result"] != "pass" and new[i]["result"] == "pass"]
    broken = [i for i in old if old[i]["result"] == "pass" and new[i]["result"] != "pass"]
    print("Fixed in %s:  %d   %s" % (b, len(fixed), " ".join(fixed)))
    print("Broken in %s: %d   %s" % (b, len(broken), " ".join(broken)))
    return 0

args = sys.argv[1:] or ["v1"]
if args[0] == "compare":
    sys.exit(compare(args[1], args[2]))
if args[0] == "show":
    for step, value in load(args[1])[args[2]].items():
        print("%-12s %s" % (step, value))
    sys.exit(0)
sys.exit(run(args[0], args[1] if len(args) > 1 else "tasks.csv"))