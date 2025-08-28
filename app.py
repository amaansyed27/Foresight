"""
Foresight - Corporate Strategy Co-pilot
Main Streamlit Application

A comprehensive corporate strategy assistant integrating:
- Market Intelligence (Finnhub API + Google Search)
- Crisis Simulation (Historical case analysis)
- Legal Inquiry (IPC knowledge base with RAG)
"""

import asyncio
import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

# Add src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'config'))

from config.settings import config
from src.app_modes import get_foresight_app, AppMode

# Streamlit page configuration
st.set_page_config(
    page_title="Foresight - Corporate Strategy Co-pilot",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .mode-card {
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid #e0e0e0;
        margin: 1rem 0;
        background-color: #f8f9fa;
    }
    .mode-card.active {
        border-color: #1f77b4;
        background-color: #e7f3ff;
    }
    .disclaimer {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 5px;
    }
    .status-green { background-color: #28a745; }
    .status-yellow { background-color: #ffc107; }
    .status-red { background-color: #dc3545; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def initialize_app():
    """Initialize the Foresight application (cached for performance)"""
    return get_foresight_app()

async def initialize_app_async():
    """Initialize the application asynchronously"""
    app = initialize_app()
    return await app.initialize()

def display_header():
    """Display the main application header"""
    st.markdown('<h1 class="main-header">🔮 Foresight - Corporate Strategy Co-pilot</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem; color: #666;">
        Integrating Market Intelligence, Crisis Simulation, and Legal Inquiry with AI
    </div>
    """, unsafe_allow_html=True)

def display_configuration_status():
    """Display configuration and service status"""
    config_status = config.get_config_status()
    
    if "✅" in config_status:
        st.success(config_status)
    elif "⚠️" in config_status:
        st.warning(config_status)
    else:
        st.error(config_status)

def display_sidebar():
    """Display sidebar with mode selection and information"""
    st.sidebar.title("🎯 Mode Selection")
    
    app = initialize_app()
    mode_descriptions = app.get_mode_descriptions()
    
    # Mode selection
    mode_options = {
        "📊 Market Intelligence": AppMode.MARKET_INTELLIGENCE,
        "🚨 Crisis Simulation": AppMode.CRISIS_SIMULATION,
        "⚖️ Legal Inquiry": AppMode.LEGAL_INQUIRY
    }
    
    selected_mode_name = st.sidebar.selectbox(
        "Select Mode:",
        list(mode_options.keys()),
        index=0
    )
    
    selected_mode = mode_options[selected_mode_name]
    
    # Display mode description
    mode_info = mode_descriptions[selected_mode.value]
    st.sidebar.markdown(f"### {mode_info['title']}")
    st.sidebar.markdown(mode_info['description'])
    
    # Display examples
    st.sidebar.markdown("**Example Queries:**")
    for example in mode_info['examples']:
        st.sidebar.markdown(f"• {example}")
    
    # Display disclaimer if present
    if 'disclaimer' in mode_info:
        st.sidebar.markdown("---")
        st.sidebar.markdown(mode_info['disclaimer'])
    
    return selected_mode

def display_initialization_status(init_result):
    """Display application initialization status"""
    if init_result["status"] == "initialized":
        st.success("🎉 Application initialized successfully!")
        
        # Display service statuses
        services = init_result["services"]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            ai_status = services["ai_service"]
            if ai_status["gemini_configured"]:
                st.markdown("🤖 **AI Service**: ✅ Ready")
            else:
                st.markdown("🤖 **AI Service**: ❌ Not configured")
        
        with col2:
            financial_status = services["financial_service"]
            if financial_status["service_available"]:
                st.markdown("📈 **Financial Data**: ✅ Ready")
            else:
                st.markdown("📈 **Financial Data**: ⚠️ Limited")
        
        with col3:
            db_status = services["document_service"]
            if "error" not in db_status:
                st.markdown(f"📚 **Document DB**: ✅ {db_status.get('total_documents', 0)} docs")
            else:
                st.markdown("📚 **Document DB**: ❌ Error")
        
        # Legal knowledge base status
        legal_kb = init_result["legal_knowledge_base"]
        if legal_kb["status"] == "initialized":
            st.info(f"📖 Legal Knowledge Base: {legal_kb['message']}")
        elif legal_kb["status"] == "already_initialized":
            st.info(f"📖 Legal Knowledge Base: {legal_kb['message']}")
        else:
            st.warning(f"📖 Legal Knowledge Base: {legal_kb['message']}")
    
    else:
        st.error(f"❌ Application initialization failed: {init_result.get('error', 'Unknown error')}")

def display_query_interface(mode):
    """Display the main query interface"""
    st.markdown("---")
    st.markdown("### 💬 Ask Your Question")
    
    # Query input
    query = st.text_area(
        "Enter your question:",
        height=100,
        placeholder=f"Ask a {mode.value.replace('_', ' ')} question..."
    )
    
    # Submit button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        submit_button = st.button("🚀 Submit Query", use_container_width=True)
    
    return query, submit_button

def display_response(response_data, mode):
    """Display the AI response in a formatted way"""
    if "error" in response_data:
        st.error(f"❌ Error: {response_data['error']}")
        return
    
    # Main response
    st.markdown("### 🤖 AI Response")
    st.markdown(response_data["response"])
    
    # Mode-specific additional information
    if mode == AppMode.MARKET_INTELLIGENCE:
        display_market_intelligence_data(response_data)
    elif mode == AppMode.CRISIS_SIMULATION:
        display_crisis_simulation_data(response_data)
    elif mode == AppMode.LEGAL_INQUIRY:
        display_legal_inquiry_data(response_data)
    
    # Search results if available
    if response_data.get("search_results"):
        display_search_results(response_data["search_results"])
    
    # Disclaimers
    if "disclaimer" in response_data:
        st.markdown("---")
        st.markdown(response_data["disclaimer"])

def display_market_intelligence_data(response_data):
    """Display market intelligence specific data"""
    if response_data.get("financial_data"):
        st.markdown("### 📊 Financial Data")
        
        financial_data = response_data["financial_data"]
        
        # Display quotes
        if financial_data.get("quotes"):
            st.markdown("#### Stock Quotes")
            quotes_df = pd.DataFrame(financial_data["quotes"]).T
            if not quotes_df.empty:
                st.dataframe(quotes_df, use_container_width=True)
        
        # Display profiles
        if financial_data.get("profiles"):
            st.markdown("#### Company Profiles")
            for symbol, profile in financial_data["profiles"].items():
                if "error" not in profile:
                    with st.expander(f"{symbol} - {profile.get('name', 'Unknown')}"):
                        st.json(profile)
    
    # Market news
    if response_data.get("market_news"):
        st.markdown("### 📰 Latest Market News")
        for news in response_data["market_news"][:3]:
            if "error" not in news:
                with st.expander(f"📰 {news.get('headline', 'No headline')}"):
                    st.markdown(f"**Source:** {news.get('source', 'Unknown')}")
                    st.markdown(f"**Summary:** {news.get('summary', 'No summary')}")
                    if news.get('url'):
                        st.markdown(f"[Read more]({news['url']})")

def display_crisis_simulation_data(response_data):
    """Display crisis simulation specific data"""
    if response_data.get("industry") and response_data.get("crisis_type"):
        st.markdown("### 🎯 Scenario Details")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Industry:** {response_data['industry'].title()}")
        with col2:
            st.markdown(f"**Crisis Type:** {response_data['crisis_type'].title()}")
    
    if response_data.get("scenario_framework"):
        st.markdown("### 📋 Scenario Framework")
        framework = response_data["scenario_framework"]
        for section, content in framework.items():
            with st.expander(f"📌 {section.title()}"):
                st.markdown(content)

def display_legal_inquiry_data(response_data):
    """Display legal inquiry specific data"""
    if response_data.get("legal_context"):
        st.markdown("### 📚 Relevant Legal Context")
        
        for i, context in enumerate(response_data["legal_context"], 1):
            with st.expander(f"📖 Legal Reference {i} (Similarity: {context.get('similarity_score', 0):.2f})"):
                st.markdown(context["content"])
                st.markdown(f"**Source:** {context.get('source', 'Unknown')}")

def display_search_results(search_results):
    """Display Google Search grounding results"""
    st.markdown("### 🔍 Supporting Information")
    
    for i, result in enumerate(search_results[:3], 1):
        with st.expander(f"🔗 Search Result {i}: {result.get('title', 'No title')}"):
            st.markdown(f"**Source:** {result.get('link', 'No link')}")
            st.markdown(f"**Summary:** {result.get('snippet', 'No snippet')}")

async def main():
    """Main application function"""
    display_header()
    
    # Configuration status
    display_configuration_status()
    
    # Initialize application
    with st.spinner("🔄 Initializing Foresight application..."):
        init_result = await initialize_app_async()
    
    display_initialization_status(init_result)
    
    if init_result["status"] != "initialized":
        st.stop()
    
    # Sidebar
    selected_mode = display_sidebar()
    
    # Main interface
    query, submit_button = display_query_interface(selected_mode)
    
    # Process query
    if submit_button and query.strip():
        app = initialize_app()
        
        with st.spinner("🤔 Thinking..."):
            response_data = await app.process_query(query, selected_mode)
        
        display_response(response_data, selected_mode)
    
    elif submit_button and not query.strip():
        st.warning("⚠️ Please enter a question to get started!")

# Session state management
if "app_initialized" not in st.session_state:
    st.session_state.app_initialized = False

# Run the application
if __name__ == "__main__":
    try:
        # Run the async main function
        asyncio.run(main())
    except ImportError as e:
        st.error(f"❌ Missing dependency: {str(e)}")
        st.markdown("**Please install the updated requirements:**")
        st.code("pip install google-genai>=0.6.0", language="bash")
        st.markdown("**Or run the setup script:**")
        st.code("python setup.py", language="bash")
    except Exception as e:
        st.error(f"❌ Application error: {str(e)}")
        st.markdown("Please check your configuration and try again.")
        
        # Show configuration help
        with st.expander("🔧 Configuration Help"):
            st.markdown("""
            **Required Environment Variables:**
            
            1. **GOOGLE_API_KEY**: Get from [Google AI Studio](https://makersuite.google.com/app/apikey)
            2. **FINNHUB_API_KEY**: Already provided in the configuration
            
            **Note:** Google Search grounding is built into Gemini 2.5 Flash - no separate search API needed!
            
            **Setup Instructions:**
            1. Copy `.env.example` to `.env`
            2. Fill in your Google API key
            3. Place the IPC PDF in the `data/` directory as `ipc.pdf`
            4. Run: `pip install -r requirements.txt`
            5. Run: `streamlit run app.py`
            """)
