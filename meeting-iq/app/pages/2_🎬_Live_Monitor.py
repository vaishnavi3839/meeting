"""Real-time Monitoring Page."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

st.set_page_config(page_title="Live Monitor", page_icon="🎬", layout="wide")

st.title("🎬 Real-Time Monitoring")

st.info("This page simulates real-time monitoring. In production, this would connect to a live meeting stream.")

# Live monitoring controls
col1, col2, col3 = st.columns(3)

with col1:
    monitoring_status = st.selectbox("Monitoring Status", ["Stopped", "Active", "Paused"])

with col2:
    update_interval = st.slider("Update Interval (seconds)", 1, 10, 5)

with col3:
    if st.button("🔄 Refresh", type="primary"):
        st.rerun()

# Current metrics
st.header("📊 Current Metrics")

metric_cols = st.columns(4)

with metric_cols[0]:
    st.metric("Current Engagement", "0.75", delta="+0.05")
with metric_cols[1]:
    st.metric("Active Speakers", "3", delta="0")
with metric_cols[2]:
    st.metric("Sentiment Score", "0.68", delta="+0.02")
with metric_cols[3]:
    st.metric("Alerts", "2", delta="1", delta_color="inverse")

# Real-time timeline
st.header("📈 Real-Time Timeline")

if monitoring_status == "Active":
    # Simulate real-time data
    timestamps = [i * 5 for i in range(20)]
    engagement_scores = [0.7 + 0.1 * (i % 10) / 10 for i in range(20)]
    sentiment_scores = [0.65 + 0.1 * ((i + 5) % 10) / 10 for i in range(20)]
    
    df_realtime = pd.DataFrame({
        "Timestamp (min)": [t/60 for t in timestamps],
        "Engagement": engagement_scores,
        "Sentiment": sentiment_scores
    })
    
    fig_realtime = go.Figure()
    
    fig_realtime.add_trace(go.Scatter(
        x=df_realtime["Timestamp (min)"],
        y=df_realtime["Engagement"],
        mode='lines+markers',
        name='Engagement',
        line=dict(color='blue', width=2)
    ))
    
    fig_realtime.add_trace(go.Scatter(
        x=df_realtime["Timestamp (min)"],
        y=df_realtime["Sentiment"],
        mode='lines+markers',
        name='Sentiment',
        line=dict(color='green', width=2)
    ))
    
    fig_realtime.update_layout(
        title="Real-Time Engagement and Sentiment",
        xaxis_title="Time (minutes)",
        yaxis_title="Score (0-1)",
        height=400
    )
    
    st.plotly_chart(fig_realtime, use_container_width=True)
else:
    st.info("Start monitoring to see real-time data.")

# Alerts timeline
st.header("🚨 Alert Timeline")

alerts_data = [
    {"timestamp": 5*60, "type": "ENGAGEMENT_DROP", "severity": "MEDIUM", "message": "Engagement decreased by 35%"},
    {"timestamp": 12*60, "type": "SPEAKER_DOMINANCE", "severity": "HIGH", "message": "Speaker_00 dominates with 55% speaking time"},
    {"timestamp": 20*60, "type": "CIRCULAR_DISCUSSION", "severity": "MEDIUM", "message": "Same 2 topics for 8 minutes"},
]

if alerts_data:
    df_alerts = pd.DataFrame(alerts_data)
    df_alerts["Time (min)"] = df_alerts["timestamp"] / 60
    
    fig_alerts = go.Figure()
    
    for severity, color in [("HIGH", "red"), ("MEDIUM", "orange"), ("LOW", "yellow")]:
        severity_alerts = df_alerts[df_alerts["severity"] == severity]
        if not severity_alerts.empty:
            fig_alerts.add_trace(go.Scatter(
                x=severity_alerts["Time (min)"],
                y=[severity] * len(severity_alerts),
                mode='markers',
                name=severity,
                marker=dict(size=15, color=color),
                text=severity_alerts["message"],
                hovertemplate="%{text}<br>Time: %{x} min<extra></extra>"
            ))
    
    fig_alerts.update_layout(
        title="Alert Timeline",
        xaxis_title="Time (minutes)",
        yaxis_title="Severity",
        height=300
    )
    
    st.plotly_chart(fig_alerts, use_container_width=True)
    
    # Alert details
    st.subheader("Alert Details")
    for alert in alerts_data:
        with st.expander(f"{alert['type']} at {alert['timestamp']/60:.1f} min - {alert['severity']}"):
            st.write(f"**Message:** {alert['message']}")
            st.write(f"**Severity:** {alert['severity']}")
            st.write(f"**Type:** {alert['type']}")
else:
    st.info("No alerts generated.")

# Intervention suggestions
st.header("💡 Intervention Suggestions")

interventions = [
    {
        "alert_type": "ENGAGEMENT_DROP",
        "suggestion": "Suggest a quick break or change of topic",
        "priority": "MEDIUM"
    },
    {
        "alert_type": "SPEAKER_DOMINANCE",
        "suggestion": "Actively invite quieter participants to share",
        "priority": "HIGH"
    }
]

if interventions:
    for intervention in interventions:
        with st.expander(f"{intervention['alert_type']} - {intervention['priority']}"):
            st.write(f"**Suggestion:** {intervention['suggestion']}")
            st.write(f"**Priority:** {intervention['priority']}")
            if st.button(f"Apply Intervention", key=f"intervention_{intervention['alert_type']}"):
                st.success(f"Intervention '{intervention['suggestion']}' applied!")
else:
    st.info("No intervention suggestions available.")
