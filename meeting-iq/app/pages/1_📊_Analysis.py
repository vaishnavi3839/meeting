"""Detailed Analysis Page."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Detailed Analysis", page_icon="📊", layout="wide")

st.title("📊 Detailed Analysis")

if "analysis_results" not in st.session_state or not st.session_state.analysis_results:
    st.warning("Please upload and analyze a meeting first from the main page.")
    st.stop()

results = st.session_state.analysis_results

# Engagement timeline with sentiment overlay
st.header("📈 Engagement Timeline with Sentiment Overlay")

engagement_timeline = results.get("engagement_timeline", {})
sentiment_analysis = results.get("sentiment_analysis", {})

if engagement_timeline and sentiment_analysis:
    timestamps = engagement_timeline.get("timestamps", [])
    scores = engagement_timeline.get("scores", [])
    sentiment_timeline = sentiment_analysis.get("sentiment_timeline", [])
    
    if timestamps and scores:
        df = pd.DataFrame({
            "Timestamp (min)": [t/60 for t in timestamps],
            "Engagement": scores,
            "Sentiment": [s.get("score", 0.5) for s in sentiment_timeline] if sentiment_timeline else scores
        })
        
        fig = go.Figure()
        
        # Engagement line
        fig.add_trace(go.Scatter(
            x=df["Timestamp (min)"],
            y=df["Engagement"],
            mode='lines',
            name='Engagement',
            line=dict(color='blue', width=2)
        ))
        
        # Sentiment line
        fig.add_trace(go.Scatter(
            x=df["Timestamp (min)"],
            y=df["Sentiment"],
            mode='lines',
            name='Sentiment',
            line=dict(color='green', width=2, dash='dash')
        ))
        
        fig.update_layout(
            title="Engagement and Sentiment Over Time",
            xaxis_title="Time (minutes)",
            yaxis_title="Score (0-1)",
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)

# Speaker distribution
st.header("👥 Speaker Distribution")

speaker_stats = results.get("speaker_statistics", {})

if speaker_stats:
    df_speakers = pd.DataFrame({
        "Speaker": list(speaker_stats.keys()),
        "Speaking Time (%)": [v*100 for v in speaker_stats.values()]
    }).sort_values("Speaking Time (%)", ascending=False)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_bar = px.bar(
            df_speakers,
            x="Speaker",
            y="Speaking Time (%)",
            title="Speaking Time Distribution (Bar Chart)",
            labels={"Speaking Time (%)": "Speaking Time (%)"}
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with col2:
        fig_pie = px.pie(
            df_speakers,
            values="Speaking Time (%)",
            names="Speaker",
            title="Speaking Time Distribution (Pie Chart)"
        )
        st.plotly_chart(fig_pie, use_container_width=True)

# Topic evolution heatmap
st.header("🔥 Topic Evolution Heatmap")

topics_data = results.get("topics", {})

if topics_data:
    topic_evolutions = topics_data.get("evolutions", [])
    
    if topic_evolutions:
        # Create heatmap data
        heatmap_data = []
        time_labels = []
        topic_labels = []
        
        for evolution in topic_evolutions:
            topic_name = evolution.get("topic_name", "Unknown")
            timeline = evolution.get("timeline", [])
            
            for point in timeline:
                time_labels.append(point.get("timestamp", 0))
                topic_labels.append(topic_name)
                heatmap_data.append(point.get("score", 0))
        
        if heatmap_data:
            df_heatmap = pd.DataFrame({
                "Time (min)": [t/60 for t in time_labels],
                "Topic": topic_labels,
                "Score": heatmap_data
            })
            
            # Pivot for heatmap
            pivot_df = df_heatmap.pivot_table(
                values="Score",
                index="Topic",
                columns="Time (min)",
                aggfunc="mean"
            )
            
            fig_heatmap = px.imshow(
                pivot_df,
                labels=dict(x="Time (minutes)", y="Topic", color="Score"),
                title="Topic Evolution Heatmap",
                aspect="auto"
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)

# Action items details
st.header("📝 Action Items Details")

action_items = results.get("action_items", [])

if action_items:
    df_actions = pd.DataFrame(action_items)
    st.dataframe(df_actions, use_container_width=True)
else:
    st.info("No action items found.")
