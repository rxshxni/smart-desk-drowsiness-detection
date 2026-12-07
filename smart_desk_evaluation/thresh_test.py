from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    balanced_accuracy_score,
    confusion_matrix
)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

df = pd.read_csv("results/frame_measurements.csv")
df = df[df["label"].isin(["open", "closed"])]
df = df.dropna(subset=["ear"])

y = (df["label"] == "closed").astype(int)
rows = []

for t in np.arange(18, 29) / 100:
    pred = (df["ear"] < t).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()

    rows.append({
        "Threshold": t,
        "Precision": precision_score(y, pred, zero_division=0),
        "Recall": recall_score(y, pred),
        "F1": f1_score(y, pred),
        "Balanced Accuracy": balanced_accuracy_score(y, pred),
        "False Positive Rate": fp / (fp + tn),
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn
    })

results = pd.DataFrame(rows)

# Save numerical results
results.to_csv(
    "results_v2/threshold_sweep.csv", index=False
)

# Generate graph
plt.figure(figsize=(10, 6))

for metric in ["Precision", "Recall", "F1", "Balanced Accuracy"]:
    plt.plot(
        results["Threshold"],
        results[metric],
        marker="o",
        label=metric
    )

plt.axvline(
    0.20, color="black", linestyle="--",
    label="Original threshold"
)

plt.xlabel("EAR Threshold")
plt.ylabel("Metric Score")
plt.title("EAR Threshold Sensitivity Analysis")
plt.xticks(results["Threshold"])
plt.ylim(0, 1.05)
plt.grid(alpha=0.25)
plt.legend()
plt.tight_layout()

plt.savefig(
    "results_v2/threshold_sweep.png", dpi=300
)

plt.close()

print(results.to_string(index=False))
print("\nSuccessfully saved CSV and PNG.")
