import streamlit as st
import sys
import os

# Add the current directory to the Python path to ensure imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from utils.ui_utils import display_custom_css, display_sidebar
except ImportError as e:
    st.error(f"Failed to import UI utilities: {e}")
    st.stop()

# Set page config
st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="expanded"
)

try:
    # Display custom CSS
    display_custom_css()

    # Display sidebar and get selected page
    page = display_sidebar()

    # Page routing with error handling
    if page == "Home":
        try:
            from pages import home
            home.home_app()
        except ImportError as e:
            st.error(f"Failed to load Home page: {e}")
        except Exception as e:
            st.error(f"Error running Home page: {e}")
            
    elif page == "Interview":
        try:
            from pages import interview
            interview.interview_app()
        except ImportError as e:
            st.error(f"Failed to load Interview page: {e}")
        except Exception as e:
            st.error(f"Error running Interview page: {e}")
            
    elif page == "History":
        try:
            from pages import history
            history.history_app()
        except ImportError as e:
            st.error(f"Failed to load History page: {e}")
        except Exception as e:
            st.error(f"Error running History page: {e}")
            
    elif page == "Resume Analyzer":
        try:
            from pages import resume_analyzer
            resume_analyzer.resume_analyzer_app()
        except ImportError as e:
            st.error(f"Failed to load Resume Analyzer page: {e}")
        except Exception as e:
            st.error(f"Error running Resume Analyzer page: {e}")
            
    else:
        # Default case for unknown pages
        st.error(f"Unknown page: {page}")
        st.info("Please select a valid page from the sidebar.")

except Exception as e:
    st.error(f"An unexpected error occurred: {e}")
    st.info("Please refresh the page and try again.")

# Set-Location -Path "e:\AI intervew agent2\AI intervew agent"
# or
# cd "e:\AI intervew agent2\AI intervew agent"