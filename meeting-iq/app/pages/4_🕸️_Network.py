"""Interactive Conversation Network Graph."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import networkx as nx

st.set_page_config(page_title="Conversation Network", page_icon="🕸️", layout="wide")

st.title("🕸️ Conversation Network Graph")

if "analysis_results" not in st.session_state or not st.session_state.analysis_results:
    st.warning("Please upload and analyze a meeting first from the main page.")
    st.stop()

results = st.session_state.analysis_results

# Network graph visualization
st.header("📊 Conversation Network")

influence_data = results.get("influence_scores", {})

if not influence_data:
    # Sample network data
    G = nx.DiGraph()
    G.add_edge("Speaker_00", "Speaker_01", weight=5)
    G.add_edge("Speaker_01", "Speaker_00", weight=3)
    G.add_edge("Speaker_00", "Speaker_02", weight=2)
    G.add_edge("Speaker_02", "Speaker_00", weight=1)
    G.add_edge("Speaker_01", "Speaker_02", weight=4)
    G.add_edge("Speaker_02", "Speaker_01", weight=2)
else:
    # Build graph from influence data
    G = nx.DiGraph()
    for speaker, metrics in influence_data.items():
        G.add_node(speaker, **metrics)

# Network statistics
st.subheader("📈 Network Statistics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Nodes", G.number_of_nodes())
with col2:
    st.metric("Edges", G.number_of_edges())
with col3:
    st.metric("Density", f"{nx.density(G):.3f}")
with col4:
    st.metric("Connected", "Yes" if nx.is_weakly_connected(G) else "No")

# Network visualization
st.subheader("🕸️ Network Graph Visualization")

# Create network graph layout
pos = nx.spring_layout(G, k=1, iterations=50)

# Extract node and edge positions
edge_x = []
edge_y = []
for edge in G.edges():
    x0, y0 = pos[edge[0]]
    x1, y1 = pos[edge[1]]
    edge_x.extend([x0, x1, None])
    edge_y.extend([y0, y1, None])

# Create edge trace
edge_trace = go.Scatter(
    x=edge_x, y=edge_y,
    line=dict(width=0.5, color='#888'),
    hoverinfo='none',
    mode='lines'
)

# Extract node positions
node_x = []
node_y = []
node_text = []
for node in G.nodes():
    x, y = pos[node]
    node_x.append(x)
    node_y.append(y)
    node_text.append(node)

# Create node trace
node_trace = go.Scatter(
    x=node_x, y=node_y,
    mode='markers+text',
    text=node_text,
    textposition="middle center",
    hoverinfo='text',
    marker=dict(
        size=20,
        color='lightblue',
        line=dict(width=2, color='black')
    )
)

# Create figure
fig = go.Figure(data=[edge_trace, node_trace],
                layout=go.Layout(
                    title='Conversation Network Graph',
                    titlefont_size=16,
                    showlegend=False,
                    hovermode='closest',
                    margin=dict(b=20, l=5, r=5, t=40),
                    annotations=[dict(
                        text="Interactive conversation network showing speaker interactions",
                        showarrow=False,
                        xref="paper", yref="paper",
                        x=0.005, y=-0.002,
                        xanchor='left', yanchor='bottom',
                        font=dict(color='gray', size=10)
                    )],
                    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    height=600
                ))

st.plotly_chart(fig, use_container_width=True)

# Influence metrics
st.header("📊 Influence Metrics")

if influence_data:
    influence_metrics = []
    for speaker, metrics in influence_data.items():
        influence_metrics.append({
            "Speaker": speaker,
            "PageRank": metrics.get("pagerank", 0.0),
            "Betweenness": metrics.get("betweenness_centrality", 0.0),
            "In-Degree": metrics.get("in_degree", 0),
            "Out-Degree": metrics.get("out_degree", 0)
        })
    
    df_influence = pd.DataFrame(influence_metrics)
    st.dataframe(df_influence, use_container_width=True)
    
    # Influence comparison chart
    st.subheader("Influence Comparison")
    
    fig_influence = go.Figure()
    
    fig_influence.add_trace(go.Bar(
        x=df_influence["Speaker"],
        y=df_influence["PageRank"],
        name="PageRank",
        marker_color='lightblue'
    ))
    
    fig_influence.add_trace(go.Bar(
        x=df_influence["Speaker"],
        y=df_influence["Betweenness"],
        name="Betweenness Centrality",
        marker_color='lightgreen'
    ))
    
    fig_influence.update_layout(
        title="Influence Metrics Comparison",
        xaxis_title="Speaker",
        yaxis_title="Score",
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig_influence, use_container_width=True)
else:
    # Sample influence data
    sample_influence = {
        "Speaker_00": {
            "pagerank": 0.35,
            "betweenness_centrality": 0.60,
            "in_degree": 2,
            "out_degree": 3
        },
        "Speaker_01": {
            "pagerank": 0.30,
            "betweenness_centrality": 0.40,
            "in_degree": 3,
            "out_degree": 2
        },
        "Speaker_02": {
            "pagerank": 0.25,
            "betweenness_centrality": 0.20,
            "in_degree": 2,
            "out_degree": 1
        }
    }
    
    influence_metrics = []
    for speaker, metrics in sample_influence.items():
        influence_metrics.append({
            "Speaker": speaker,
            "PageRank": metrics["pagerank"],
            "Betweenness": metrics["betweenness_centrality"],
            "In-Degree": metrics["in_degree"],
            "Out-Degree": metrics["out_degree"]
        })
    
    df_influence = pd.DataFrame(influence_metrics)
    st.dataframe(df_influence, use_container_width=True)
    
    # Influence comparison chart
    st.subheader("Influence Comparison")
    
    fig_influence = go.Figure()
    
    fig_influence.add_trace(go.Bar(
        x=df_influence["Speaker"],
        y=df_influence["PageRank"],
        name="PageRank",
        marker_color='lightblue'
    ))
    
    fig_influence.add_trace(go.Bar(
        x=df_influence["Speaker"],
        y=df_influence["Betweenness"],
        name="Betweenness Centrality",
        marker_color='lightgreen'
    ))
    
    fig_influence.update_layout(
        title="Influence Metrics Comparison",
        xaxis_title="Speaker",
        yaxis_title="Score",
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig_influence, use_container_width=True)

# Top influencers
st.header("🏆 Top Influencers")

if influence_data or "sample_influence" in locals():
    top_influencers = df_influence.nlargest(3, "PageRank")
    
    st.subheader("Most Influential Speakers (by PageRank)")
    for idx, row in top_influencers.iterrows():
        st.write(f"**{row['Speaker']}**: PageRank = {row['PageRank']:.3f}, "
                f"Betweenness = {row['Betweenness']:.3f}")
