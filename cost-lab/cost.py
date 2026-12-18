# cost.py - what does one task cost, and is the answer right?
#   cost.py                       use settings.json
#   cost.py router=all_small      try another setting without changing the file
#   cost.py compare               all four routers side by side
import csv, json, sys

with open("models.json", encoding="utf-8") as f:
    MODELS = json.load(f)
with open("settings.json", encoding="utf-8") as f:
    SETTINGS = json.load(f)
INSTRUCTIONS = 1000        # tokens of fixed instructions that go with every question
GATE = 37                  # quality today. A cheaper setting may not go below this.
HARD = ["refund", "money back", "cancel", "complain", "compare", "why", "hurt", "charged", "missing"]

def choose_model(question, router):
    if router == "all_large":
        return "large"
    if router == "all_small":
        return "small"
    if router == "by_length":                       # a short question must be easy?
        return "small" if len(question) < 45 else "large"
    if router == "by_topic":                        # money, anger, safety, comparing
        return "large" if any(w in question.lower() for w in HARD) else "small"
    sys.exit("Unknown router: " + router)

def run_task(task, s):
    name = choose_model(task["question"], s["router"])
    m = MODELS[name]
    docs = min(int(task["doc_tokens"]), s["max_doc_tokens"])
    answer = int(task["answer_tokens"])
    fixed = INSTRUCTIONS * (MODELS["cached_input"] if s["cache"] else 1)
    cost = ((fixed + docs) * m["input"] + answer * m["output"]) / 1000
    enough = docs >= int(task["needed_doc_tokens"])   # did we cut away the line it needed?
    right = enough and task[name + "_is_right"] == "yes"
    return {"id": task["id"], "model": name, "cost": cost, "right": right,
            "seconds": m["seconds_to_start"] + answer / m["tokens_per_second"]}

def run_all(s, path="tasks.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        done = [run_task(t, s) for t in csv.DictReader(f)]
    n, right, model_cost = len(done), sum(d["right"] for d in done), sum(d["cost"] for d in done)
    seconds = sorted(d["seconds"] for d in done)
    return {"n": n, "right": right, "small": sum(d["model"] == "small" for d in done),
            "per_task": model_cost / n, "per_right": model_cost / max(right, 1),
            "full": (model_cost + (n - right) * MODELS["fix_a_wrong_answer"]) / n,
            "p50": seconds[n // 2], "p95": seconds[int(n * 0.95) - 1], "wrong": [d["id"] for d in done if not d["right"]]}

def report(s):
    r = run_all(s)
    print("Settings:", ", ".join("%s=%s" % (k, str(v).lower()) for k, v in s.items()))
    print("Right answers:              %d of %d   wrong: %s" % (r["right"], r["n"], " ".join(r["wrong"])))
    print("Sent to the small model:    %d of %d" % (r["small"], r["n"]))
    print("Model cost per task:        INR %.2f" % r["per_task"])
    print("Cost per RIGHT answer:      INR %.2f" % r["per_right"])
    print("Full cost per task:         INR %.2f   (a person fixes every wrong answer for INR %d)" % (r["full"], MODELS["fix_a_wrong_answer"]))
    print("Waiting time:               %.1f s typical, %.1f s for the slowest 5%%" % (r["p50"], r["p95"]))
    print("10000 tasks a month:        INR %s for the models" % format(round(r["per_task"] * 10000), ","))
    print("QUALITY GATE (%d):          %s" % (GATE, "open" if r["right"] >= GATE else "CLOSED, do not release"))
    return 0 if r["right"] >= GATE else 1

if __name__ == "__main__":
    if sys.argv[1:] == ["compare"]:
        print("%-12s %8s %12s %12s %8s" % ("router", "right", "model cost", "full cost", "slowest"))
        for name in ("all_large", "all_small", "by_length", "by_topic"):
            r = run_all(dict(SETTINGS, router=name))
            print("%-12s %5d/%d %8.2f INR %8.2f INR %6.1f s" % (name, r["right"], r["n"], r["per_task"], r["full"], r["p95"]))
        sys.exit()
    for a in sys.argv[1:]:
        key, value = a.split("=", 1)
        if key not in SETTINGS:
            sys.exit("Unknown setting: " + key)
        SETTINGS[key] = {"true": True, "false": False}.get(value, int(value) if value.isdigit() else value)
    sys.exit(report(SETTINGS))