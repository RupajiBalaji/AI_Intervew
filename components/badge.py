import streamlit as st
from config import BADGE_DEFINITIONS

def display_badges():
    st.write("**Your Badges:**")
    if st.session_state.badges:
        for badge_name in st.session_state.badges:
            badge_info = BADGE_DEFINITIONS.get(badge_name, {"description": "", "icon": "🏅"})
            st.markdown(f"""
            <div class="badge">
                {badge_info['icon']} {badge_name}
                <div class="badge-description">{badge_info['description']}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.write("Complete interviews to earn badges!")