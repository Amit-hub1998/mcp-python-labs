# approve.py - the step for a person, not for the agent. In real life, protect it with a login.
#   approve.py                                  show what is waiting
#   approve.py yes 1 "I saw the photo"          allow number 1
#   approve.py no 1 "no proof yet"              refuse number 1
import getpass, json, sys
from datetime import datetime

with open("waiting.json", encoding="utf-8") as f:
    waiting = json.load(f)
if len(sys.argv) < 4:
    for i, w in enumerate(waiting, 1):
        print("%d. %s wants INR %d for %s (%s)" % (i, w["customer"], w["amount"], w["order"], w["reason"]))
    sys.exit("Nothing is waiting." if not waiting else 0)
item = waiting.pop(int(sys.argv[2]) - 1)
item.update(time=datetime.now().isoformat(timespec="seconds"), decision="approved" if sys.argv[1] == "yes" else "refused",
            reason=sys.argv[3], decided_by=getpass.getuser())
with open("audit.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps(item) + "\n")
with open("waiting.json", "w", encoding="utf-8") as f:
    json.dump(waiting, f, indent=1)
print("Written to audit.jsonl:", item["decision"], item["order"], "by", item["decided_by"])