import streamlit as st
import os
from dotenv import load_dotenv
from agents import ResearchAgents
from data_loader import DataLoader

load_dotenv()

print("ok")

# Streamlit UI Title
st.title("📚 Virtual Research Assistant")

# Retrieve the API key from environment variables
groq_api_key = os.getenv("GROQ_API_KEY")

# Check if API key is set, else stop execution
if not groq_api_key:
    st.error("GROQ_API_KEY is missing. Please set it in your environment variables.")
    st.stop()

# Initialize AI Agents for summarization and analysis
agents = ResearchAgents(groq_api_key)

# Initialize DataLoader for fetching research papers
data_loader = DataLoader()

# Input field for the user to enter a research topic
query = st.text_input("Enter a research topic:")

# When the user clicks "Search"
if st.button("Search"):
    if not query.strip():
        st.warning("Please enter a topic to search.")
    else:
        with st.spinner("Fetching research papers..."):
            try:
                arxiv_papers = data_loader.fetch_arxiv_papers(query)
            except Exception as fetch_err:
                st.error(f"Fetch failed: {fetch_err}")
                arxiv_papers = []

            all_papers = arxiv_papers

            if not all_papers:
                st.error("No papers found. Try a different topic.")
            else:
                processed_papers = []

                for paper in all_papers:
                    try:
                        summary = agents.summarize_paper(paper.get('summary', ''))
                    except Exception as s_err:
                        summary = f"Summarization failed: {s_err}"
                    try:
                        adv_dis = agents.analyze_advantages_disadvantages(summary)
                    except Exception as a_err:
                        adv_dis = f"Analysis failed: {a_err}"

                    processed_papers.append({
                        "title": paper.get("title", "Untitled"),
                        "link": paper.get("link", ""),
                        "summary": summary,
                        "advantages_disadvantages": adv_dis,
                    })

                st.subheader("Top Research Papers:")
                for i, paper in enumerate(processed_papers, 1):
                    st.markdown(f"### {i}. {paper['title']}")  # Paper title
                    if paper['link']:
                        st.markdown(f"🔗 [Read Paper]({paper['link']})")  # Paper link
                    st.write(f"*Summary:* {paper['summary']}")  # Paper summary
                    st.write(f"{paper['advantages_disadvantages']}")  # Pros/cons analysis
                    st.markdown("---")  # Separator between papers