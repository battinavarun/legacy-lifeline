"""
app.py - Legacy Lifeline: Main Streamlit Web Application
The frontend UI that users interact with.

Run this with: streamlit run app.py
"""

import streamlit as st
import time
import os
from converter import convert_legacy_code
from utils import (
    detect_language, 
    count_lines, 
    estimate_conversion_time,
    get_sample_codes,
    upload_file_to_s3,
    create_s3_bucket_if_not_exists
)

# ─────────────────────────────────────────────
# PAGE CONFIGURATION
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Legacy Lifeline | AI Code Modernizer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS STYLING
# Makes the app look professional and modern
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Main header styling */
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    
    .main-header h1 {
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0;
        background: linear-gradient(90deg, #e94560, #0f3460);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .main-header p {
        font-size: 1.1rem;
        color: #a0a0b0;
        margin-top: 0.5rem;
    }
    
    /* Feature badges */
    .badge {
        display: inline-block;
        background: #e94560;
        color: white;
        padding: 0.2rem 0.7rem;
        border-radius: 20px;
        font-size: 0.8rem;
        margin: 0.2rem;
        font-weight: 600;
    }
    
    /* Result card */
    .result-card {
        background: #f8f9fa;
        border-left: 4px solid #e94560;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Stats display */
    .stat-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
    }
    
    .stat-number {
        font-size: 2rem;
        font-weight: 800;
    }
    
    /* AWS badge */
    .aws-badge {
        background: #ff9900;
        color: #232f3e;
        padding: 0.3rem 0.8rem;
        border-radius: 5px;
        font-weight: 700;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HEADER SECTION
# ─────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>⚡ Legacy Lifeline</h1>
    <p>AI-Powered Code Modernization for Bharat | Built on Amazon Bedrock</p>
    <span class="badge">🤖 Claude 3.5 Sonnet</span>
    <span class="badge">☁️ Amazon Bedrock</span>
    <span class="badge">🐍 Python 3.12</span>
    <span class="badge">🇮🇳 AI for Bharat</span>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SIDEBAR - Settings and Info
# ─────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/9/93/Amazon_Web_Services_Logo.svg/320px-Amazon_Web_Services_Logo.svg.png", width=150)
    st.markdown("---")
    
    st.markdown("### 🎯 How It Works")
    st.markdown("""
    1. **Paste** your legacy C/C++/Java code
    2. **Select** the source language
    3. **Click** Convert to Python
    4. **Download** the modern Python code + docs
    """)
    
    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    
    save_to_s3 = st.checkbox(
        "💾 Save results to Amazon S3", 
        value=False,
        help="Store your converted files in AWS cloud storage"
    )
    
    show_explanation = st.checkbox(
        "📖 Show AI Explanation", 
        value=True,
        help="Show the AI's explanation of what it changed"
    )
    
    st.markdown("---")
    st.markdown("### 🏆 Team")
    st.markdown("""
    **Team:** Insight Architects  
    **Leader:** BATTINA VARUN  
    **Hackathon:** AWS AI for Bharat 2026
    """)
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center;">
        <span class="aws-badge">Powered by AWS</span>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# STATS ROW
# ─────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(label="⚡ Time Saved", value="80%", delta="vs manual coding")
with col2:
    st.metric(label="🌐 Languages", value="3", delta="C, C++, Java")
with col3:
    st.metric(label="🤖 AI Model", value="Claude 3.5", delta="Sonnet")
with col4:
    st.metric(label="☁️ Cloud", value="AWS", delta="Bedrock + Lambda")

st.markdown("---")


# ─────────────────────────────────────────────
# MAIN CONVERSION INTERFACE
# ─────────────────────────────────────────────
st.markdown("## 🔄 Convert Your Legacy Code")

# Tabs for different input methods
tab1, tab2, tab3 = st.tabs(["✏️ Paste Code", "📁 Upload File", "🎯 Try Demo"])

# ── TAB 1: PASTE CODE ──
with tab1:
    col_input, col_settings = st.columns([3, 1])
    
    with col_settings:
        source_lang = st.selectbox(
            "Source Language",
            ["C", "C++", "Java"],
            index=0,
            help="Select the programming language of your legacy code"
        )
        
        st.markdown("**Auto-detected:**")
        
    with col_input:
        legacy_code = st.text_area(
            "Paste your legacy code here:",
            height=300,
            placeholder="""// Paste your C, C++, or Java code here
// Example:
#include <stdio.h>
int main() {
    printf("Hello, World!\\n");
    return 0;
}""",
            key="paste_code"
        )
    
    # Auto-detect language
    if legacy_code.strip():
        detected = detect_language(legacy_code)
        lines = count_lines(legacy_code)
        est_time = estimate_conversion_time(legacy_code)
        
        with col_settings:
            if detected != "Unknown":
                st.success(f"🎯 Detected: **{detected}**")
            st.info(f"📏 Lines: **{lines}**")
            st.info(f"⏱️ Est. time: **{est_time}**")
    
    convert_btn = st.button(
        "🚀 Convert to Python 3.12", 
        type="primary", 
        use_container_width=True,
        key="convert_paste"
    )
    
    if convert_btn and legacy_code.strip():
        _run_conversion(legacy_code, source_lang, save_to_s3, show_explanation)
    elif convert_btn:
        st.warning("⚠️ Please paste some code first!")


# ── TAB 2: UPLOAD FILE ──
with tab2:
    uploaded_file = st.file_uploader(
        "Upload your legacy code file",
        type=["c", "cpp", "java", "h", "cc", "cxx"],
        help="Upload a .c, .cpp, or .java file"
    )
    
    if uploaded_file:
        file_content = uploaded_file.read().decode("utf-8")
        detected_lang = detect_language(file_content)
        
        # Auto-select language based on extension
        ext_map = {".c": "C", ".cpp": "C++", ".cc": "C++", ".cxx": "C++", ".java": "Java"}
        file_ext = os.path.splitext(uploaded_file.name)[1].lower()
        file_lang = ext_map.get(file_ext, detected_lang if detected_lang != "Unknown" else "C")
        
        st.success(f"✅ File uploaded: **{uploaded_file.name}** | Language: **{file_lang}** | Lines: **{count_lines(file_content)}**")
        
        with st.expander("👀 Preview uploaded code"):
            st.code(file_content[:1000] + ("..." if len(file_content) > 1000 else ""), language=file_lang.lower())
        
        file_lang_select = st.selectbox("Confirm Language:", ["C", "C++", "Java"], 
                                         index=["C", "C++", "Java"].index(file_lang) if file_lang in ["C", "C++", "Java"] else 0)
        
        if st.button("🚀 Convert File to Python 3.12", type="primary", use_container_width=True, key="convert_file"):
            _run_conversion(file_content, file_lang_select, save_to_s3, show_explanation)


# ── TAB 3: DEMO ──
with tab3:
    st.markdown("### 🎯 Try with Sample Legacy Code")
    st.markdown("These are pre-loaded examples perfect for testing and your demo video!")
    
    samples = get_sample_codes()
    sample_choice = st.selectbox("Choose a sample:", list(samples.keys()))
    
    sample_code = samples[sample_choice]
    sample_lang = sample_choice.split(" - ")[0]
    
    st.code(sample_code, language=sample_lang.lower().replace("c++", "cpp"))
    
    if st.button("🚀 Convert This Sample", type="primary", use_container_width=True, key="convert_demo"):
        _run_conversion(sample_code, sample_lang, save_to_s3, show_explanation)


# ─────────────────────────────────────────────
# CONVERSION FUNCTION
# This runs when user clicks the Convert button
# ─────────────────────────────────────────────
def _run_conversion(code: str, language: str, save_s3: bool, show_exp: bool):
    """Run the AI conversion and display results."""
    
    st.markdown("---")
    st.markdown("## 🤖 AI Conversion in Progress...")
    
    # Progress bar animation
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("📤 Sending code to Amazon Bedrock...")
    progress_bar.progress(20)
    time.sleep(0.5)
    
    status_text.text("🧠 Claude AI is analyzing the code logic...")
    progress_bar.progress(40)
    
    try:
        # THE ACTUAL CONVERSION HAPPENS HERE
        result = convert_legacy_code(code, language)
        
        progress_bar.progress(70)
        status_text.text("📝 Generating documentation...")
        time.sleep(0.3)
        
        progress_bar.progress(90)
        status_text.text("✅ Conversion complete!")
        time.sleep(0.3)
        
        progress_bar.progress(100)
        status_text.empty()
        
        # ── DISPLAY RESULTS ──
        st.success("🎉 Conversion Successful! Your code has been modernized.")
        
        # Metrics
        original_lines = count_lines(code)
        converted_lines = count_lines(result["python_code"])
        
        m1, m2, m3 = st.columns(3)
        m1.metric("Original Lines", original_lines)
        m2.metric("Python Lines", converted_lines)
        m3.metric("Language", f"{language} → Python 3.12")
        
        st.markdown("---")
        
        # ── PYTHON CODE OUTPUT ──
        st.markdown("### 🐍 Converted Python 3.12 Code")
        st.code(result["python_code"], language="python")
        
        # Download button for Python code
        st.download_button(
            label="⬇️ Download Python Code",
            data=result["python_code"],
            file_name="modernized_code.py",
            mime="text/plain",
            use_container_width=True
        )
        
        # ── EXPLANATION ──
        if show_exp and result.get("explanation"):
            st.markdown("---")
            st.markdown("### 📖 What the AI Changed & Why")
            st.info(result["explanation"])
        
        # ── README ──
        st.markdown("---")
        st.markdown("### 📄 Auto-Generated README.md")
        readme_content = result.get("full_readme", result.get("readme", ""))
        if readme_content:
            with st.expander("📄 View README.md", expanded=False):
                st.markdown(readme_content)
            
            st.download_button(
                label="⬇️ Download README.md",
                data=readme_content,
                file_name="README.md",
                mime="text/markdown",
                use_container_width=True
            )
        
        # ── SAVE TO S3 ──
        if save_s3:
            st.markdown("---")
            st.markdown("### ☁️ Saving to Amazon S3...")
            try:
                create_s3_bucket_if_not_exists()
                
                # Save original code
                upload_file_to_s3(code, f"original.{language.lower().replace('+', 'p')}", "uploads")
                # Save converted code
                upload_file_to_s3(result["python_code"], "modernized_code.py", "outputs")
                # Save README
                if readme_content:
                    upload_file_to_s3(readme_content, "README.md", "outputs")
                
                st.success("✅ Files saved to Amazon S3 successfully!")
            except Exception as e:
                st.warning(f"⚠️ S3 save failed (check AWS credentials): {e}")
    
    except Exception as e:
        progress_bar.progress(0)
        status_text.empty()
        st.error(f"❌ Conversion failed: {str(e)}")
        st.markdown("""
        **Troubleshooting:**
        - Check your AWS credentials are configured correctly
        - Ensure Amazon Bedrock is enabled in ap-south-1 region  
        - Make sure you have access to Claude 3.5 Sonnet model
        - Check your internet connection
        """)


# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <strong>Legacy Lifeline</strong> | Built for AWS AI for Bharat Hackathon 2026<br>
    Team: Insight Architects | Powered by Amazon Bedrock + Claude 3.5 Sonnet<br>
    <em>Accelerating India's Digital Transformation, One Codebase at a Time 🇮🇳</em>
</div>
""", unsafe_allow_html=True)