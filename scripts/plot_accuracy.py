# plot_accuracy.py
# Draws a line chart of eval accuracy and retrieval over time.
# Run it from the project folder:  python scripts/plot_accuracy.py

import matplotlib.pyplot as plt

# --- Piece 1 + 2: read eval/history.md and pull out the numbers ---

dates = []
accuracy = []
retrieval = []

with open("eval/history.md", encoding="utf-8") as f:
    lines = f.readlines()

for line in lines:
    line = line.strip()
    if not line.startswith("| 20"):   # skip header and |---| lines
        continue
    cells = line.split("|")
    date = cells[1].strip()
    acc = float(cells[3].split("(")[1].split("%")[0])   # "11/11 (100%)" -> 100.0
    ret = float(cells[4].split("(")[1].split("%")[0])   # "6/8 (75%)"    -> 75.0
    dates.append(date)
    accuracy.append(acc)
    retrieval.append(ret)

# Show what we found, so you can check it
for i in range(len(dates)):
    print(dates[i], accuracy[i], retrieval[i])

# --- Piece 3: draw the chart ---

# Use run numbers (1, 2, 3...) because some runs share the same date
runs = []
labels = []
for i in range(len(dates)):
    runs.append(i + 1)
    labels.append("Run " + str(i + 1) + "\n" + dates[i])

plt.figure(figsize=(10, 5))
plt.plot(runs, accuracy, marker="o", label="Answer accuracy")
plt.plot(runs, retrieval, marker="o", label="Retrieval (found the right doc)")
plt.xticks(runs, labels)
plt.ylim(50, 105)
plt.ylabel("Score (%)")
plt.title("Ask the Docs: eval results over time")
plt.legend()
plt.grid(alpha=0.3)

# --- Piece 4: save it ---

plt.tight_layout()
plt.savefig("eval/accuracy.png", dpi=150)
print("Saved chart to eval/accuracy.png")
