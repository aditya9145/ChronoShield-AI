import streamlit as st
import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import hashlib
from datetime import datetime, timedelta

st.title("ChronoShield AI – Next Gen Fraud Sentinel 🚨")

# ----------------------------
# 1. Simulated Data
# ----------------------------
NUM_ACCOUNTS = 50
NUM_TXNS = 500
NUM_EMPLOYEES = 10

accounts = pd.DataFrame({"AccountID": [f"A{1000+i}" for i in range(NUM_ACCOUNTS)],
                         "Branch": np.random.choice(["B1","B2","B3"], NUM_ACCOUNTS)})

transactions = pd.DataFrame({
    "TxnID": [f"T{1000+i}" for i in range(NUM_TXNS)],
    "Sender": np.random.choice(accounts["AccountID"], NUM_TXNS),
    "Receiver": np.random.choice(accounts["AccountID"], NUM_TXNS),
    "Amount": np.random.randint(5000,500000,NUM_TXNS),
    "Mode": np.random.choice(["Cheque","RTGS","ECS"], NUM_TXNS),
    "Timestamp": [datetime.now()-timedelta(days=np.random.randint(0,30)) for _ in range(NUM_TXNS)]
})
transactions = transactions[transactions["Sender"] != transactions["Receiver"]]

# Employees
employees = pd.DataFrame({
    "EmployeeID": [f"E{100+i}" for i in range(NUM_EMPLOYEES)],
    "Branch": np.random.choice(["B1","B2","B3"], NUM_EMPLOYEES)
})

# ----------------------------
# 2. Temporal Digital DNA
# ----------------------------
def generate_dna(row):
    string = f"{row['TxnID']}_{row['Sender']}_{row['Receiver']}_{row['Amount']}_{row['Timestamp']}"
    return hashlib.sha256(string.encode()).hexdigest()
transactions["DigitalDNA"] = transactions.apply(generate_dna, axis=1)

# ----------------------------
# 3. Sequence Anomaly Detector (Simulated)
# ----------------------------
transactions["SequenceAnomalyScore"] = np.random.rand(len(transactions))

# ----------------------------
# 4. Insider Risk Module (Simulated)
# ----------------------------
transactions["EmployeeID"] = np.random.choice(employees["EmployeeID"], len(transactions))
transactions["InsiderRisk"] = np.random.rand(len(transactions))*0.5

# ----------------------------
# 5. Graph Anomaly
# ----------------------------
transactions["GraphRisk"] = np.random.rand(len(transactions))*0.5

# ----------------------------
# 6. Composite Risk Score
# ----------------------------
transactions["RiskScore"] = (transactions["SequenceAnomalyScore"] + transactions["InsiderRisk"] + transactions["GraphRisk"])
transactions["RiskScore"] = transactions["RiskScore"].apply(lambda x: min(x,1.0))
transactions["Flagged"] = transactions["RiskScore"] > 0.7

# ----------------------------
# 7. Streamlit Dashboard
# ----------------------------
st.sidebar.header("Filters")
branch_filter = st.sidebar.multiselect("Branch", accounts["Branch"].unique(), default=accounts["Branch"].unique())
mode_filter = st.sidebar.multiselect("Mode", ["Cheque","RTGS","ECS"], default=["Cheque","RTGS","ECS"])
risk_filter = st.sidebar.slider("Min Risk Score",0.0,1.0,0.0,0.05)

filtered_txns = transactions[
    (transactions["Sender"].isin(accounts[accounts["Branch"].isin(branch_filter)]["AccountID"])) &
    (transactions["Mode"].isin(mode_filter)) &
    (transactions["RiskScore"]>=risk_filter)
]

st.subheader(f"Transactions ({len(filtered_txns)})")
st.dataframe(filtered_txns[["TxnID","Sender","Receiver","Amount","Mode","EmployeeID","RiskScore","Flagged"]])

# Graph Visualization
st.subheader("Suspicious Fund Flow Graph")
G = nx.DiGraph()
for idx,row in filtered_txns.iterrows():
    G.add_edge(row["Sender"], row["Receiver"], weight=row["Amount"])
plt.figure(figsize=(12,6))
pos = nx.spring_layout(G,k=0.5)
nx.draw(G,pos,with_labels=True,node_color='lightgreen',node_size=500,arrows=True)
edge_labels = nx.get_edge_attributes(G,'weight')
nx.draw_networkx_edge_labels(G,pos,edge_labels={k:int(v) for k,v in edge_labels.items()})
st.pyplot(plt)

# Alerts Panel
st.subheader("⚠️ Alerts")
alerts = filtered_txns[filtered_txns["Flagged"]]
st.dataframe(alerts[["TxnID","Sender","Receiver","Amount","Mode","EmployeeID","RiskScore"]])
st.write(f"Total Alerts: {len(alerts)}")

# Timeline / Path Simulation
st.subheader("Sample Fund Path Timeline")
if len(alerts)>0:
    sample = alerts.iloc[0]
    st.write(f"TxnID: {sample['TxnID']} | Sender: {sample['Sender']} | Receiver: {sample['Receiver']} | EmployeeID: {sample['EmployeeID']}")
    st.line_chart(pd.DataFrame({
        "TimeStep":[1,2,3],
        "SimulatedBalance":[1000000,1000000-sample['Amount'],500000]
    }))
else:
    st.write("No flagged transactions for timeline demo.")
