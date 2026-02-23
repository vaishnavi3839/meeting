"""Personality Profiles and Team Insights."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Personality Profiles", page_icon="👥", layout="wide")

st.title("👥 Personality Profiles & Team Insights")

if "analysis_results" not in st.session_state or not st.session_state.analysis_results:
    st.warning("Please upload and analyze a meeting first from the main page.")
    st.stop()

results = st.session_state.analysis_results

# Personality profiles
st.header("🎭 Personality Profiles")

personality_profiles = results.get("personality_profiles", {})

if personality_profiles:
    profiles_data = []
    for speaker, profile in personality_profiles.items():
        profiles_data.append({
            "Speaker": speaker,
            "Archetype": profile.get("archetype", "Unknown"),
            "Confidence": profile.get("confidence", 0.0),
            "Traits": str(profile.get("traits", {}))
        })
    
    df_profiles = pd.DataFrame(profiles_data)
    st.dataframe(df_profiles, use_container_width=True)
    
    # Archetype distribution
    archetype_counts = df_profiles["Archetype"].value_counts()
    
    fig_archetypes = px.pie(
        values=archetype_counts.values,
        names=archetype_counts.index,
        title="Team Archetype Distribution"
    )
    st.plotly_chart(fig_archetypes, use_container_width=True)
else:
    # Sample data for demo
    sample_profiles = {
        "Speaker_00": {
            "archetype": "Facilitator",
            "confidence": 0.85,
            "traits": {"facilitator": 0.85, "analytical": 0.65, "executor": 0.55}
        },
        "Speaker_01": {
            "archetype": "Analytical",
            "confidence": 0.78,
            "traits": {"analytical": 0.78, "facilitator": 0.45, "observer": 0.60}
        },
        "Speaker_02": {
            "archetype": "Creative",
            "confidence": 0.72,
            "traits": {"creative": 0.72, "facilitator": 0.55, "executor": 0.40}
        }
    }
    
    profiles_data = []
    for speaker, profile in sample_profiles.items():
        profiles_data.append({
            "Speaker": speaker,
            "Archetype": profile["archetype"],
            "Confidence": profile["confidence"],
            "Traits": str(profile["traits"])
        })
    
    df_profiles = pd.DataFrame(profiles_data)
    st.dataframe(df_profiles, use_container_width=True)
    
    # Archetype distribution
    archetype_counts = df_profiles["Archetype"].value_counts()
    
    fig_archetypes = px.pie(
        values=archetype_counts.values,
        names=archetype_counts.index,
        title="Team Archetype Distribution"
    )
    st.plotly_chart(fig_archetypes, use_container_width=True)

# Team composition
st.header("👥 Team Composition Analysis")

team_composition = results.get("team_composition", {})

if not team_composition:
    team_composition = {
        "team_size": 3,
        "archetypes": ["Facilitator", "Analytical", "Creative"],
        "compatibility_score": 0.82,
        "expected_outcomes": [
            "Improved consensus building",
            "Data-driven decision making",
            "Innovative solutions"
        ]
    }

col1, col2 = st.columns(2)

with col1:
    st.metric("Team Size", team_composition.get("team_size", 0))
    st.metric("Compatibility Score", f"{team_composition.get('compatibility_score', 0)*100:.1f}%")

with col2:
    st.write("**Archetypes:**")
    for archetype in team_composition.get("archetypes", []):
        st.write(f"- {archetype}")

st.subheader("Expected Outcomes")
for outcome in team_composition.get("expected_outcomes", []):
    st.write(f"✓ {outcome}")

# Team optimization recommendations
st.header("💡 Team Optimization Recommendations")

recommendations = results.get("team_recommendations", [])

if not recommendations:
    recommendations = [
        {
            "meeting_type": "brainstorming",
            "recommended_archetypes": ["Creative", "Facilitator"],
            "rationale": "High creativity and facilitation needed for brainstorming"
        },
        {
            "meeting_type": "decision_making",
            "recommended_archetypes": ["Analytical", "Executor", "Facilitator"],
            "rationale": "Balanced team with analysis, execution, and facilitation"
        }
    ]

for rec in recommendations:
    with st.expander(f"Recommendation for {rec.get('meeting_type', 'Unknown')}"):
        st.write(f"**Recommended Archetypes:** {', '.join(rec.get('recommended_archetypes', []))}")
        st.write(f"**Rationale:** {rec.get('rationale', 'N/A')}")
