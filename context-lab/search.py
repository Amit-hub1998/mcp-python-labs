# search.py - version 2: naive search and smart search side by side.
import glob, os, re, sys

KB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kb")
TODAY = "2026-12-15"

def load_docs():
    docs = []
    for path in sorted(glob.glob(os.path.join(KB, "*.md"))):
        with open(path, encoding="utf-8") as f:
            header, body = f.read().split("\n\n", 1)
        doc = {"source": os.path.basename(path), "text": body.strip()}
        for line in header.splitlines():          # topic, effective, expires
            key, value = line.split(":", 1)
            doc[key.strip()] = value.strip()
        docs.append(doc)
    return docs

SKIP = {"what", "when", "does", "long", "take", "this", "that", "with", "have", "from", "about", "will", "your", "much", "many"}

def score(question, text):
    # Match the important words of the question ("return" also matches "returned").
    # A text that covers more different words wins. Repeats only break a tie.
    keys = {w.rstrip("s") for w in re.findall(r"[a-z]+", question.lower()) if len(w) > 3 and w not in SKIP}
    words = re.findall(r"[a-z]+", text.lower())
    covered = sum(1 for k in keys if any(w.startswith(k) for w in words))
    repeats = sum(1 for w in words if any(w.startswith(k) for k in keys))
    return covered * 100 + repeats

def naive_search(question, top=3):
    docs = sorted(load_docs(), key=lambda d: -score(question, d["text"]))
    return docs[:top]

def current_docs(today=TODAY):
    # 1. Freshness: drop documents that are not valid today. For each topic the newest one wins.
    newest = {}
    for d in load_docs():
        if d["effective"] > today or (d["expires"] and d["expires"] < today):
            continue
        if d["topic"] not in newest or d["effective"] > newest[d["topic"]]["effective"]:
            newest[d["topic"]] = d
    return list(newest.values())

def smart_search(question, top=2, today=TODAY):
    # 2. Small pieces: score paragraphs, not whole documents.
    pieces = []
    for d in current_docs(today):
        for para in d["text"].split("\n\n")[1:]:
            pieces.append({"source": d["source"], "effective": d["effective"], "text": para})
    pieces.sort(key=lambda p: -score(question, p["text"]))
    # 3. Top few only, and each piece keeps its source for the citation.
    return [p for p in pieces[:top] if score(question, p["text"]) > 0]

def show(question, results):
    context = "\n\n".join(
        ("[%s, effective %s] " % (r["source"], r["effective"]) if "effective" in r and "topic" not in r else "") + r["text"]
        for r in results)
    print("Question:", question)
    print("Sent to the model, best match first:")
    for r in results:
        print("  ", r["source"])
    print("Context size:", len(context), "characters, about", len(context) // 4, "tokens")
    print("-" * 60)
    print(context)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "smart"
    question = " ".join(sys.argv[2:]) or "Can I return my headphones after 20 days?"
    show(question, naive_search(question) if mode == "naive" else smart_search(question))