import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

df = pd.read_csv(
    "data/raw/01_Dynamic_Supply_Chain/"
    "dynamic_supply_chain_logistics_dataset.csv"
)

# Create a folder for our analysis results
Path("reports").mkdir(exist_ok=True)

# Count observations in each risk category
risk_counts = df["risk_classification"].value_counts()

# Create a bar chart
risk_counts.plot(
    kind="bar",
    color=["#DC4545", "#E5A32C", "#269B65"]
)

plt.title("Logistics Risk Classification Distribution")
plt.xlabel("Risk Category")
plt.ylabel("Number of Records")
plt.xticks(rotation=0)
plt.tight_layout()

# Save the chart
plt.savefig("reports/risk_distribution.png", dpi=300)

plt.show()