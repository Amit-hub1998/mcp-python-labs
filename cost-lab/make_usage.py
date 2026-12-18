# make_usage.py - creates usage.csv: one line for every call of the agents in December. Made-up data.
import random

random.seed(18)
TEAMS = {"support": (90, 0.75), "sales": (40, 0.60), "returns": (30, 0.70)}     # calls per day, share of the small model
lines, call = ["call_id,date,team,task_id,model,tokens,cost_inr"], 0

def add(day, team, task, model, tokens):
    global call
    call += 1
    price = 0.14 if model == "small" else 1.40       # INR per 1000 tokens, questions and answers mixed
    lines.append("%d,2026-12-%02d,%s,%s,%s,%d,%.2f" % (call, day, team, task, model, tokens, tokens * price / 1000))

for day in range(1, 18):
    for team, (calls, small) in TEAMS.items():
        if day == 10 and team == "sales":
            calls = 85                                # sale day, announced in the calendar
        for i in range(calls):
            model = "small" if random.random() < small else "large"
            add(day, team, "%s-%02d-%03d" % (team[:3].upper(), day, i + 1), model, random.randrange(2200, 3400))
    if day == 16:
        for _ in range(640):                          # one task, again and again
            add(day, "returns", "RET-16-014", "large", random.randrange(5200, 5800))

with open("usage.csv", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
with open("calendar.txt", "w", encoding="utf-8") as f:
    f.write("2026-12-10: one-day sale. The sales team expects about twice the normal questions.\n")
print("Created usage.csv with %d calls, and calendar.txt" % call)