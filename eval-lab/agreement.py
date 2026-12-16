# agreement.py - compares the AI judge with a human.   agreement.py judge_1.csv
import csv, sys

def table(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {r["id"].strip(): r for r in csv.DictReader(f)}

human, judge = table("human_labels.csv"), table(sys.argv[1])
missing = [i for i in human if i not in judge]
if missing:
    sys.exit("The judge gave no verdict for: " + " ".join(missing))
verdict = {i: judge[i]["verdict"].strip().lower() for i in human}
same = [i for i in human if verdict[i] == human[i]["human"]]
print("%s agrees with the human on %d of %d replies (%d%%)" % (sys.argv[1], len(same), len(human), 100 * len(same) // len(human)))
for title, wrong in (("Too kind (judge pass, human fail)", "pass"), ("Too strict (judge fail, human pass)", "fail")):
    ids = [i for i in human if i not in same and verdict[i] == wrong]
    print("%s: %d" % (title, len(ids)))
    for i in ids:
        print("   %s  human: %s" % (i, human[i]["why"]))
good = len(same) >= 0.9 * len(human)
print("TRUST THE JUDGE:", "yes, for this kind of reply" if good else "not yet, improve the rubric")