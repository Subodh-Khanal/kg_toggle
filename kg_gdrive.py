import streamlit as st
import networkx as nx
from pyvis.network import Network
import pandas as pd
import gdown

# ---------------------------
# Helper to load CSVs from Google Drive
# ---------------------------
def load_csv(file_id, output):
    url = f"https://drive.google.com/uc?id={file_id}"
    gdown.download(url, output, quiet=True)
    return pd.read_csv(output)

# ---------------------------
# Load Data (replace with your real file IDs)
# ---------------------------
NODES_FILE_ID = "1asIu4rCr9ogGBTv1s9DKVXzmfIGY9lM0"
EDGES_FILE_ID = "1GhUOQT_4-p5CrgJZG2izXN-E1jUDFfK8"

nodes = load_csv(NODES_FILE_ID, "nodes.csv")
edges = load_csv(EDGES_FILE_ID, "edges.csv")

# ---------------------------
# Build Graph
# ---------------------------
G = nx.DiGraph()

# Add nodes with group/type
for _, row in nodes.iterrows():
    G.add_node(row["id"], label=row["label"], type=row["type"])

# Add edges with relation
for _, row in edges.iterrows():
    G.add_edge(row["source"], row["target"], relation=row["relation"])

# ---------------------------
# Generate Interactive Graph
# ---------------------------
net = Network(height="600px", width="100%", directed=True)
net.from_nx(G)

# Add edge labels
for edge in net.edges:
    src, dst = edge["from"], edge["to"]
    rel = G.edges[src, dst]["relation"]
    edge["title"] = rel
    edge["label"] = rel

html_file = "aircraft_graph.html"
net.save_graph(html_file)

# ---------------------------
# Streamlit UI
# ---------------------------
st.title("Aircraft System Parts Knowledge Graph (from CSV)")

# Search functionality with dropdown
search_part = st.selectbox("Select a node to explore:", [""] + sorted(G.nodes))
if search_part:
    neighbors_out = list(G.successors(search_part))
    neighbors_in = list(G.predecessors(search_part))

    st.subheader(f"Connections for {search_part}:")
    for n in neighbors_out:
        st.write(f"- {search_part} → {G.edges[search_part, n]['relation']} → {n}")
    for n in neighbors_in:
        st.write(f"- {n} → {G.edges[n, search_part]['relation']} → {search_part}")

# Show graph
with open(html_file, "r", encoding="utf-8") as f:
    st.components.v1.html(f.read(), height=650)
