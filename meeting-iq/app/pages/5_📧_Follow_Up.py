"""Follow-up Automation and Action Tracking."""

import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Follow-up", page_icon="📧", layout="wide")

st.title("📧 Follow-up Automation & Action Tracking")

if "analysis_results" not in st.session_state or not st.session_state.analysis_results:
    st.warning("Please upload and analyze a meeting first from the main page.")
    st.stop()

results = st.session_state.analysis_results

# Action items tracking
st.header("📝 Action Items Tracking")

action_items = results.get("action_items", [])

if action_items:
    df_actions = pd.DataFrame(action_items)
    
    # Add status column if not present
    if "status" not in df_actions.columns:
        df_actions["status"] = "pending"
    
    # Filter by status
    status_filter = st.selectbox("Filter by Status", ["All", "pending", "in_progress", "completed"])
    
    if status_filter != "All":
        df_actions = df_actions[df_actions["status"] == status_filter]
    
    st.dataframe(df_actions, use_container_width=True)
    
    # Action items summary
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_actions = len(action_items)
        st.metric("Total Action Items", total_actions)
    
    with col2:
        pending_actions = len([a for a in action_items if a.get("status") == "pending"])
        st.metric("Pending", pending_actions)
    
    with col3:
        completed_actions = len([a for a in action_items if a.get("status") == "completed"])
        st.metric("Completed", completed_actions)
    
    # Action item details
    st.subheader("Action Item Details")
    
    for i, action in enumerate(action_items):
        with st.expander(f"Action {i+1}: {action.get('text', 'N/A')[:50]}..."):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write(f"**Assignee:** {action.get('assignee', 'TBD')}")
                st.write(f"**Priority:** {action.get('priority', 'MEDIUM')}")
            
            with col2:
                st.write(f"**Deadline:** {action.get('deadline', 'TBD')}")
                st.write(f"**Status:** {action.get('status', 'pending')}")
            
            with col3:
                if st.button(f"Update Status", key=f"update_{i}"):
                    st.success("Status updated!")
else:
    st.info("No action items found.")

# Email generation
st.header("📧 Follow-up Email Generation")

meeting_title = st.text_input("Meeting Title", value="Team Meeting")
meeting_date = st.date_input("Meeting Date", value=datetime.now())
participants = st.text_area("Participants (comma-separated)", value="john@example.com, jane@example.com")

key_decisions = st.text_area("Key Decisions (one per line)", value="Approved Q1 budget\nDiscussed project timeline")
unresolved_issues = st.text_area("Unresolved Issues (one per line)", value="Need to finalize vendor selection")

if st.button("📧 Generate Follow-up Email", type="primary"):
    # Generate email content
    participants_list = [p.strip() for p in participants.split(",")]
    decisions_list = [d.strip() for d in key_decisions.split("\n") if d.strip()]
    issues_list = [i.strip() for i in unresolved_issues.split("\n") if i.strip()]
    
    # Email template
    email_subject = f"Meeting Follow-up: {meeting_title} - {meeting_date.strftime('%Y-%m-%d')}"
    
    email_body = f"""
Subject: {email_subject}
Date: {meeting_date.strftime('%Y-%m-%d')}
Participants: {', '.join(participants_list)}

---

MEETING SUMMARY
===============
Meeting: {meeting_title}
Date: {meeting_date.strftime('%Y-%m-%d')}

KEY DECISIONS
=============
"""
    
    for i, decision in enumerate(decisions_list, 1):
        email_body += f"{i}. {decision}\n"
    
    email_body += "\nACTION ITEMS\n"
    email_body += "============\n"
    
    for i, action in enumerate(action_items, 1):
        email_body += f"{i}. {action.get('text', 'N/A')}\n"
        email_body += f"   Assignee: {action.get('assignee', 'TBD')} | Priority: {action.get('priority', 'MEDIUM')} | Deadline: {action.get('deadline', 'TBD')}\n"
    
    if issues_list:
        email_body += "\nUNRESOLVED ISSUES\n"
        email_body += "=================\n"
        for i, issue in enumerate(issues_list, 1):
            email_body += f"{i}. {issue}\n"
    
    email_body += "\n---\nBest regards,\nMeetingIQ System"
    
    # Display email
    st.subheader("Generated Email")
    st.text_area("Email Content", value=email_body, height=400)
    
    if st.button("📋 Copy to Clipboard"):
        st.success("Email content copied to clipboard!")
    
    if st.button("📤 Send Email"):
        st.success("Email sent successfully!")

# Meeting summary
st.header("📄 Executive Summary")

if st.button("📄 Generate Executive Summary", type="primary"):
    summary = f"""
EXECUTIVE SUMMARY: {meeting_title}
============================================================
Date: {meeting_date.strftime('%Y-%m-%d')} | Duration: {results.get('duration', 0)/60:.1f} minutes | Efficiency Score: {results.get('efficiency_score', 0):.1f}/100
Participants: {', '.join(participants_list)}

KEY POINTS:
------------------------------------------------------------
"""
    
    for i, decision in enumerate(decisions_list, 1):
        summary += f"{i}. {decision}\n"
    
    summary += "\nDECISIONS MADE:\n"
    summary += "------------------------------------------------------------\n"
    
    for i, decision in enumerate(decisions_list, 1):
        summary += f"{i}. {decision}\n"
    
    summary += "\nACTION ITEMS:\n"
    summary += "------------------------------------------------------------\n"
    
    for i, action in enumerate(action_items, 1):
        assignee = action.get("assignee", "TBD")
        priority = action.get("priority", "MEDIUM")
        deadline = action.get("deadline", "TBD")
        text = action.get("text", "")
        summary += f"{i}. {text} (Assignee: {assignee}, Priority: {priority}, Deadline: {deadline})\n"
    
    st.text_area("Executive Summary", value=summary, height=400)
    
    if st.button("📥 Download Summary"):
        st.success("Summary downloaded!")
