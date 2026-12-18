# budget.py - who spends what, and is something strange going on?
import csv, sys
from collections import defaultdict

BUDGET = {"support": 3000, "sales": 2500, "returns": 1500}      # INR for December
TODAY, DAYS = 17, 31

spend = defaultdict(lambda: defaultdict(float))
with open("usage.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        spend[row["team"]][int(row["date"][-2:])] += float(row["cost_inr"])

print("%-9s %10s %10s %7s   %s" % ("team", "spent", "budget", "used", "if it goes on like this"))
alarms = 0
for team, budget in BUDGET.items():
    total = sum(spend[team].values())
    forecast = total / TODAY * DAYS
    print("%-9s %10.0f %10d %6.0f%%   %.0f INR%s" % (team, total, budget, 100 * total / budget, forecast,
                                                       "  OVER BUDGET" if forecast > budget else ""))
for team in BUDGET:
    days = sorted(spend[team].values())
    normal = days[len(days) // 2]                               # the middle day is a fair "normal"
    for day, cost in sorted(spend[team].items()):
        if cost > 1.8 * normal:
            alarms += 1
            print("ALERT: %s spent %.0f INR on 2026-12-%02d. A normal day is %.0f INR." % (team, cost, day, normal))
sys.exit(1 if alarms else 0)