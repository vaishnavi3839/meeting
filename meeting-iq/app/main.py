"""Main Streamlit dashboard for MeetingIQ."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Optional
import sys
import os
from pathlib import Path

# Note: The dashboard works in demo mode without importing the analysis modules
# The analyze_meeting() function uses sample data, so imports are optional
# If you want to use full analysis, uncomment and fix the imports below:
#
# # Add project root and src to path
# current_file = Path(__file__).resolve()
# project_root = current_file.parent.parent
# src_path = project_root / "src"
# if str(project_root) not in sys.path:
#     sys.path.insert(0, str(project_root))
# if str(src_path) not in sys.path:
#     sys.path.insert(0, str(src_path))
# 
# try:
#     from src.cv_engine.engagement_scorer import EngagementScorer
#     from src.nlp_engine.transcriber import Transcriber
#     from src.algorithms.efficiency_calculator import EfficiencyCalculator
#     MODULES_AVAILABLE = True
# except ImportError:
#     MODULES_AVAILABLE = False

st.set_page_config(
    page_title="MeetingIQ - AI-Powered Meeting Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "meeting_data" not in st.session_state:
    st.session_state.meeting_data = None
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = None

def main():
    """Main dashboard page."""
    st.title("📊 MeetingIQ - AI-Powered Meeting Intelligence")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        uploaded_file = st.file_uploader(
            "Upload Meeting Video/Audio",
            type=["mp4", "avi", "mov", "mp3", "wav", "m4a"],
            help="Upload a video or audio file to analyze"
        )
        
        if uploaded_file:
            if st.button("🔍 Analyze Meeting", type="primary"):
                with st.spinner("Analyzing meeting... This may take a few minutes."):
                    try:
                        # Save uploaded file temporarily
                        import tempfile
                        import os
                        
                        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                            tmp_file.write(uploaded_file.read())
                            tmp_path = tmp_file.name
                        
                        # Perform analysis (simplified for demo)
                        results = analyze_meeting(tmp_path)
                        
                        st.session_state.meeting_data = {
                            "filename": uploaded_file.name,
                            "path": tmp_path
                        }
                        st.session_state.analysis_results = results
                        
                        st.success("Analysis complete!")
                        
                        # Cleanup
                        os.unlink(tmp_path)
                        
                    except Exception as e:
                        st.error(f"Analysis failed: {str(e)}")
        
        st.markdown("---")
        st.header("📈 Navigation")
        st.info("Use the pages menu above to view detailed analysis.")
    
    # Main content
    if st.session_state.analysis_results:
        display_overview(st.session_state.analysis_results)
    else:
        display_welcome()
    
def display_welcome():
    """Display welcome screen."""
    st.header("Welcome to MeetingIQ")
    st.markdown("""
    ### Get started:
    1. **Upload** a meeting video or audio file using the sidebar
    2. **Analyze** the meeting to get insights
    3. **Explore** detailed analysis using the pages menu
    
    ### Features:
    - 📊 **Engagement Analysis**: Real-time engagement scoring
    - 🎭 **Sentiment Analysis**: Track meeting sentiment over time
    - 👥 **Speaker Dynamics**: Analyze speaker participation and influence
    - 🕸️ **Conversation Network**: Visualize interaction patterns
    - 📝 **Action Items**: Automatic extraction and tracking
    - 📧 **Follow-up Automation**: Generate meeting summaries and emails
    """)
    
    # Sample metrics display
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Efficiency Score", "N/A", delta=None)
    with col2:
        st.metric("Avg Engagement", "N/A", delta=None)
    with col3:
        st.metric("Speakers", "N/A", delta=None)
    with col4:
        st.metric("Duration", "N/A", delta=None)

def display_overview(results: Dict):
    """Display analysis overview."""
    st.header("📊 Meeting Overview")
    
    # Key metrics
    efficiency_score = results.get("efficiency_score", 0.0)
    avg_engagement = results.get("avg_engagement", 0.0)
    num_speakers = results.get("num_speakers", 0)
    duration = results.get("duration", 0.0)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Efficiency Score",
            f"{efficiency_score:.1f}/100",
            delta=f"{efficiency_score - 70:.1f}" if efficiency_score else None,
            delta_color="normal"
        )
    with col2:
        st.metric(
            "Avg Engagement",
            f"{avg_engagement*100:.1f}%",
            delta=f"{(avg_engagement - 0.6)*100:.1f}%" if avg_engagement else None
        )
    with col3:
        st.metric("Speakers", num_speakers)
    with col4:
        st.metric("Duration", f"{duration/60:.1f} min")
    
    st.markdown("---")
    
    # Engagement timeline
    st.subheader("📈 Engagement Timeline")
    engagement_timeline = results.get("engagement_timeline", {})
    
    if engagement_timeline:
        timestamps = engagement_timeline.get("timestamps", [])
        scores = engagement_timeline.get("scores", [])
        
        if timestamps and scores:
            df = pd.DataFrame({
                "Timestamp (min)": [t/60 for t in timestamps],
                "Engagement Score": scores
            })
            
            fig = px.line(
                df,
                x="Timestamp (min)",
                y="Engagement Score",
                title="Engagement Over Time",
                labels={"Engagement Score": "Engagement (0-1)"}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    # Sentiment overlay
    st.subheader("🎭 Sentiment Analysis")
    sentiment_data = results.get("sentiment_analysis", {})
    
    if sentiment_data:
        col1, col2 = st.columns(2)
        
        with col1:
            overall_sentiment = sentiment_data.get("overall_sentiment", "NEUTRAL")
            st.metric("Overall Sentiment", overall_sentiment)
        
        with col2:
            sentiment_score = sentiment_data.get("average_score", 0.5)
            st.metric("Sentiment Score", f"{sentiment_score:.2f}")
        
        # Sentiment distribution
        sentiment_dist = sentiment_data.get("sentiment_distribution", {})
        if sentiment_dist:
            df_sentiment = pd.DataFrame({
                "Sentiment": list(sentiment_dist.keys()),
                "Percentage": [v*100 for v in sentiment_dist.values()]
            })
            
            fig_sentiment = px.pie(
                df_sentiment,
                values="Percentage",
                names="Sentiment",
                title="Sentiment Distribution"
            )
            st.plotly_chart(fig_sentiment, use_container_width=True)
    
    # Speaker distribution
    st.subheader("👥 Speaker Distribution")
    speaker_stats = results.get("speaker_statistics", {})
    
    if speaker_stats:
        df_speakers = pd.DataFrame({
            "Speaker": list(speaker_stats.keys()),
            "Speaking Time (%)": [v*100 for v in speaker_stats.values()]
        }).sort_values("Speaking Time (%)", ascending=False)
        
        fig_speakers = px.bar(
            df_speakers,
            x="Speaker",
            y="Speaking Time (%)",
            title="Speaking Time Distribution",
            labels={"Speaking Time (%)": "Speaking Time (%)"}
        )
        fig_speakers.update_layout(height=400)
        st.plotly_chart(fig_speakers, use_container_width=True)
    
    # Action items
    st.subheader("📝 Action Items")
    action_items = results.get("action_items", [])
    
    if action_items:
        for i, action in enumerate(action_items, 1):
            with st.expander(f"Action {i}: {action.get('text', 'N/A')[:50]}..."):
                st.write(f"**Assignee:** {action.get('assignee', 'TBD')}")
                st.write(f"**Priority:** {action.get('priority', 'MEDIUM')}")
                st.write(f"**Deadline:** {action.get('deadline', 'TBD')}")
    else:
        st.info("No action items found.")

def analyze_meeting(file_path: str) -> Dict:
    """
    Analyze meeting (simplified demo implementation).
    
    In production, this would use the full analysis pipeline.
    """
    # Placeholder analysis results
    import random
    
    # Simulate analysis results
    timestamps = [i * 30 for i in range(20)]  # 30-second intervals
    scores = [random.uniform(0.5, 0.9) for _ in range(20)]
    
    return {
        "efficiency_score": random.uniform(65, 85),
        "avg_engagement": random.uniform(0.6, 0.8),
        "num_speakers": random.randint(3, 6),
        "duration": random.uniform(15, 45) * 60,  # seconds
        "engagement_timeline": {
            "timestamps": timestamps,
            "scores": scores
        },
        "sentiment_analysis": {
            "overall_sentiment": random.choice(["POSITIVE", "NEUTRAL", "NEGATIVE"]),
            "average_score": random.uniform(0.4, 0.7),
            "sentiment_distribution": {
                "POSITIVE": random.uniform(0.3, 0.6),
                "NEGATIVE": random.uniform(0.1, 0.3),
                "NEUTRAL": 0.2
            }
        },
        "speaker_statistics": {
            "Speaker_00": random.uniform(0.15, 0.35),
            "Speaker_01": random.uniform(0.15, 0.35),
            "Speaker_02": random.uniform(0.10, 0.25),
            "Speaker_03": random.uniform(0.10, 0.20)
        },
        "action_items": [
            {
                "text": "Review quarterly budget proposal",
                "assignee": "John Doe",
                "priority": "HIGH",
                "deadline": "2024-12-31"
            },
            {
                "text": "Schedule follow-up meeting",
                "assignee": "Jane Smith",
                "priority": "MEDIUM",
                "deadline": "2024-12-15"
            }
        ]
    }

if __name__ == "__main__":
    main()
