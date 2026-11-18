import sys
from agent import ask_with_tools
from eval_set import EVAL_SET

label = sys.argv[1] if len(sys.argv) > 1 else "run"
lines = []
passed = 0

for item in EVAL_SET:
    history = []
    for question in item["turns"]:
        answer = ask_with_tools(question, history)

    text = answer.split("(Sources:")[0].lower()
    missing = [word for word in item["must"] if word not in text]
    forbidden = [word for word in item["must_not"] if word in text]
    ok = not missing and not forbidden
    if ok:
        passed += 1

    lines.append(f"[{item['id']}] {item['angle']}")
    lines.append("Q: " + " → ".join(item["turns"]))
    lines.append("A: " + answer)
    lines.append("GOOD ANSWER: " + item["good"])
    lines.append("AUTO CHECK: " + ("pass" if ok else f"FAIL  missing={missing}  forbidden={forbidden}"))
    lines.append("YOUR MARK: ")
    lines.append("-" * 60)
    print(item["id"], "pass" if ok else "FAIL")

summary = f"AUTO CHECK: {passed} of {len(EVAL_SET)} passed"
lines.append(summary)
print(summary)

with open(f"eval_{label}.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"Saved to eval_{label}.txt")
