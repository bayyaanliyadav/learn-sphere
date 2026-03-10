import streamlit as st
import os
import json
import pandas as pd
import plotly.express as px
from groq import Groq
from datetime import datetime

# --- CONFIGURATION & INITIALIZATION ---
st.set_page_config(
    page_title="Learn Sphere | AI Education",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Groq Client
# Note: Set your GROQ_API_KEY in your environment variables or Streamlit secrets
API_KEY = os.environ.get("GROQ_API_KEY", "")
client = Groq(api_key=API_KEY)

# Session State Initialization
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "learning_path" not in st.session_state:
    st.session_state.learning_path = None
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None
if "score" not in st.session_state:
    st.session_state.score = 0

# --- HELPER FUNCTIONS ---
def get_groq_response(prompt, system_prompt="You are a professional educational consultant."):
    """Fetches a response from Groq using the Llama3 model."""
    if not API_KEY:
        return "Please configure your GROQ_API_KEY to enable AI features."
    
    try:
        completion = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2048
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error connecting to Groq: {str(e)}"

# --- UI COMPONENTS ---
def sidebar_navigation():
    with st.sidebar:
        st.title("Learn Sphere 🎓")
        st.markdown("---")
        page = st.radio(
            "Navigate",
            ["Dashboard", "AI Learning Path", "Auto-Quiz Generator", "Study Assistant"]
        )
        st.markdown("---")
        st.info("Powered by Groq LPU™ for lightning-fast inference.")
        return page

def dashboard_page():
    st.header("Welcome back, Learner! 👋")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Courses in Progress", "4", "+1 this week")
    with col2:
        st.metric("Study Hours", "24h", "12% vs last week")
    with col3:
        st.metric("Average Quiz Score", "88%", "+2%")

    st.subheader("Your Progress Overview")
    df = pd.DataFrame({
        "Subject": ["Math", "Physics", "AI", "History", "Coding"],
        "Progress": [85, 60, 95, 40, 75]
    })
    fig = px.bar(df, x="Subject", y="Progress", color="Subject", title="Completion Percentage by Subject")
    st.plotly_chart(fig, use_container_width=True)

def learning_path_page():
    st.header("🗺️ AI Personalized Learning Path")
    st.write("Tell us what you want to learn, and our AI will build a structured roadmap for you.")
    
    topic = st.text_input("What subject or skill do you want to master?", placeholder="e.g., Quantum Computing for Beginners")
    duration = st.select_slider("Select learning duration (Weeks)", options=[1, 2, 4, 8, 12])
    
    if st.button("Generate Roadmap"):
        with st.spinner("Analyzing curriculum and building your sphere..."):
            prompt = f"Create a structured {duration}-week learning path for the topic: {topic}. Break it down into weekly modules with specific goals and resources."
            roadmap = get_groq_response(prompt, "You are an expert curriculum designer.")
            st.session_state.learning_path = roadmap
    
    if st.session_state.learning_path:
        st.markdown(st.session_state.learning_path)
        st.download_button("Download Roadmap", st.session_state.learning_path, file_name="roadmap.txt")

def quiz_generator_page():
    st.header("📝 Auto-Quiz Generator")
    st.write("Generate custom quizzes based on any text content.")
    
    context = st.text_area("Paste the study material here:", height=200)
    num_questions = st.slider("Number of questions", 3, 10, 5)
    
    if st.button("Create Quiz"):
        with st.spinner("Generating questions..."):
            prompt = f"Based on the following text, generate {num_questions} multiple-choice questions with 4 options and the correct answer. Format the output clearly.\n\nText: {context}"
            quiz = get_groq_response(prompt, "You are a teacher creating a quiz. Provide questions, options, and answers.")
            st.session_state.quiz_data = quiz
            
    if st.session_state.quiz_data:
        st.markdown("### Your Custom Quiz")
        st.write(st.session_state.quiz_data)

def study_assistant_page():
    st.header("🤖 AI Study Assistant")
    st.write("Ask questions about your subjects and get instant explanations.")

    # Chat UI
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask anything..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            response = get_groq_response(prompt)
            st.markdown(response)
            st.session_state.chat_history.append({"role": "assistant", "content": response})

# --- MAIN EXECUTION ---
def main():
    if not API_KEY:
        st.warning("⚠️ **API Key Missing:** Please set the `GROQ_API_KEY` environment variable to use AI features.")
    
    page = sidebar_navigation()

    if page == "Dashboard":
        dashboard_page()
    elif page == "AI Learning Path":
        learning_path_page()
    elif page == "Auto-Quiz Generator":
        quiz_generator_page()
    elif page == "Study Assistant":
        study_assistant_page()

if __name__ == "__main__":
    main()