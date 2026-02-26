import streamlit as st
import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import hashlib
from datetime import datetime, timedelta

st.set_page_config(layout="wide")
st.title("ChronoShield AI – Composite Risk & Network Fraud Detection Engine 🚨")

# ----------------------------
# 1. Simulated Data Layer
# ----------------------------
NUM_ACCOUNTS = 50
NUM_TXNS = 500
NUM_EMPLOYEES = 10

accounts = pd.DataFrame({
    "AccountID": [f"A{1000+i}" for i in range(NUM_ACCOUNTS)],
    "Branch": np.random.choice(["B1","B2","B3"], NUM_ACCOUNTS)
})

transactions = pd.DataFrame({
    "TxnID": [f"T{1000+i}" for i in range(NUM_TXNS)],
    "Sender": np.random.choice(accounts["AccountID"], NUM_TXNS),
    "Receiver": np.random.choice(accounts["AccountID"], NUM_TXNS),
    "Amount": np.random.randint(5000,500000,NUM_TXNS),
    "Mode": np.random.choice(["Cheque","RTGS","ECS"], NUM_TXNS),
    "Timestamp": [datetime.now()-timedelta(days=np.random.randint(0,30)) for _ in range(NUM_TXNS)]
})

transactions = transactions[transactions["Sender"] != transactions["Receiver"]]

employees = pd.DataFrame({
    "EmployeeID": [f"E{100+i}" for i in range(NUM_EMPLOYEES)],
    "Branch": np.random.choice(["B1","B2","B3"], NUM_EMPLOYEES)
})

transactions["EmployeeID"] = np.random.choice(employees["EmployeeID"], len(transactions))

# ----------------------------
# 2. Digital DNA Hashing
# ----------------------------
def generate_dna(row):
    string = f"{row['TxnID']}_{row['Sender']}_{row['Receiver']}_{row['Amount']}_{row['Timestamp']}"
    return hashlib.sha256(string.encode()).hexdigest()

transactions["DigitalDNA"] = transactions.apply(generate_dna, axis=1)

# ----------------------------
# 3. Statistical Transaction Anomaly (Z-score)
# ----------------------------
mean_amt = transactions["Amount"].mean()
std_amt = transactions["Amount"].std()

transactions["AmountZScore"] = (transactions["Amount"] - mean_amt) / std_amt
transactions["SequenceAnomalyScore"] = transactions["AmountZScore"].abs()

transactions["SequenceAnomalyScore"] = (
    transactions["SequenceAnomalyScore"] /
    transactions["SequenceAnomalyScore"].max()
).clip(0,1)

# ----------------------------
# 4. Insider Activity Risk
# ----------------------------
employee_txn_count = transactions["EmployeeID"].value_counts()
transactions["EmployeeTxnCount"] = transactions["EmployeeID"].map(employee_txn_count)

transactions["InsiderRisk"] = (
    transactions["EmployeeTxnCount"] /
    transactions["EmployeeTxnCount"].max()
).clip(0,1)

# ----------------------------
# 5. Graph Centrality Risk
# ----------------------------
G_full = nx.from_pandas_edgelist(
    transactions,
    "Sender",
    "Receiver",
    create_using=nx.DiGraph()
)

centrality = nx.degree_centrality(G_full)

transactions["GraphRisk"] = transactions["Sender"].map(centrality)
transactions["GraphRisk"] = transactions["GraphRisk"].fillna(0)

transactions["GraphRisk"] = (
    transactions["GraphRisk"] /
    transactions["GraphRisk"].max()
).clip(0,1)

# ----------------------------
# 6. Composite Weighted Risk Score
# ----------------------------
W1 = 0.4   # Transaction anomaly weight
W2 = 0.3   # Insider activity weight
W3 = 0.3   # Network centrality weight

transactions["RiskScore"] = (
    W1 * transactions["SequenceAnomalyScore"] +
    W2 * transactions["InsiderRisk"] +
    W3 * transactions["GraphRisk"]
).clip(0,1)

transactions["Flagged"] = transactions["RiskScore"] > 0.75

# ----------------------------
# 7. Sidebar Filters
# ----------------------------
st.sidebar.header("Filters")

branch_filter = st.sidebar.multiselect(
    "Branch",
    accounts["Branch"].unique(),
    default=accounts["Branch"].unique()
)

mode_filter = st.sidebar.multiselect(
    "Mode",
    ["Cheque","RTGS","ECS"],
    default=["Cheque","RTGS","ECS"]
)

risk_filter = st.sidebar.slider(
    "Minimum Risk Score",
    0.0,1.0,0.0,0.05
)

filtered_txns = transactions[
    (transactions["Sender"].isin(
        accounts[accounts["Branch"].isin(branch_filter)]["AccountID"]
    )) &
    (transactions["Mode"].isin(mode_filter)) &
    (transactions["RiskScore"] >= risk_filter)
]

# ----------------------------
# 8. Transaction Table (Transparent Breakdown)
# ----------------------------
st.subheader(f"Transactions ({len(filtered_txns)})")

st.dataframe(filtered_txns[[
    "TxnID","Sender","Receiver","Amount","Mode",
    "SequenceAnomalyScore",
    "InsiderRisk",
    "GraphRisk",
    "RiskScore",
    "Flagged"
]])

# ----------------------------
# 9. Suspicious Fund Flow Graph
# ----------------------------
st.subheader("Suspicious Fund Flow Network")

G = nx.DiGraph()

for _, row in filtered_txns.iterrows():
    G.add_edge(row["Sender"], row["Receiver"], weight=row["Amount"])

plt.figure(figsize=(12,6))
pos = nx.spring_layout(G, k=0.5)

nx.draw(
    G, pos,
    with_labels=True,
    node_color='lightgreen',
    node_size=500,
    arrows=True
)

edge_labels = nx.get_edge_attributes(G,'weight')
nx.draw_networkx_edge_labels(
    G,pos,
    edge_labels={k:int(v) for k,v in edge_labels.items()}
)

st.pyplot(plt)

# ----------------------------
# 10. Alerts Panel
# ----------------------------
st.subheader("⚠️ High Risk Alerts")

alerts = filtered_txns[filtered_txns["Flagged"]]

st.dataframe(alerts[[
    "TxnID","Sender","Receiver","Amount",
    "EmployeeID","RiskScore"
]])

st.write(f"Total Alerts: {len(alerts)}")

# ----------------------------
# 11. Timeline Simulation
# ----------------------------
st.subheader("Sample Fund Flow Timeline")

if len(alerts) > 0:
    sample = alerts.iloc[0]

    st.write(
        f"TxnID: {sample['TxnID']} | "
        f"Sender: {sample['Sender']} | "
        f"Receiver: {sample['Receiver']} | "
        f"Employee: {sample['EmployeeID']}"
    )

    timeline_df = pd.DataFrame({
        "TimeStep":[1,2,3],
        "SimulatedBalance":[
            1000000,
            1000000 - sample['Amount'],
            500000
        ]
    })

    st.line_chart(timeline_df.set_index("TimeStep"))

else:
    st.write("No high-risk transactions available for timeline demo.")
