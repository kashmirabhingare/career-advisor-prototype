# app.py
import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="Personalized Career & Skills Advisor", layout="wide")

# ----- Static knowledge base (MVP) -----
career_map = {
    "Data Analyst": {
        "skills": ["python", "sql", "excel", "statistics"],
        "resources": [
            {"title": "Data Analysis with Python (Coursera)", "url": "https://coursera.org"},
            {"title": "SQL for Data Science (free video)", "url": "https://youtube.com"}
        ]
    },
    "Frontend Developer": {
        "skills": ["html", "css", "javascript", "react"],
        "resources": [
            {"title": "FreeCodeCamp Frontend", "url": "https://freecodecamp.org"},
            {"title": "React Official Tutorial", "url": "https://react.dev"}
        ]
    },
    "Backend Developer": {
        "skills": ["python", "django", "sql", "api"],
        "resources": [
            {"title": "Django for Beginners", "url": "https://djangoproject.com"},
            {"title": "REST API tutorial", "url": "https://restfulapi.net"}
        ]
    },
    "Machine Learning Engineer": {
        "skills": ["python", "ml", "pandas", "tensorflow"],
        "resources": [
            {"title": "Intro to ML (Coursera)", "url": "https://coursera.org"},
            {"title": "Hands-on ML book", "url": "https://github.com/ageron/handson-ml"}
        ]
    },
    "Product Manager": {
        "skills": ["communication", "roadmapping", "analytics", "stakeholder management"],
        "resources": [
            {"title": "Product Management Foundations", "url": "https://coursera.org"},
            {"title": "One-page product spec (blog)", "url": "https://medium.com"}
        ]
    },
    "Cybersecurity Analyst": {
        "skills": ["networking", "linux", "security", "python"],
        "resources": [
            {"title": "Intro to Cybersecurity", "url": "https://cybrary.it"},
            {"title": "Linux basics", "url": "https://linuxjourney.com"}
        ]
    }
}

# Helper: normalized skill set
def normalize(s):
    return s.strip().lower()

all_skills = sorted({skill for v in career_map.values() for skill in v["skills"]})

# ----- UI -----
st.title("🚀 Personalized Career & Skills Advisor — Prototype")
st.markdown("Enter your skills and get career suggestions + a gap analysis. Built for demo/submission.")

with st.sidebar:
    st.header("Your profile")
    name = st.text_input("Name (optional)")
    goal = st.selectbox("Goal", ["Explore careers", "Target a specific role", "Upskill for promotion"])
    selected = st.multiselect("Select your skills (pick and type extras)", options=all_skills)
    extras = st.text_input("Any other skills (comma-separated)?", help="e.g., leadership, statistics")
    st.markdown("---")
    st.markdown("Export & demo")
    include_report = st.checkbox("Include report download", value=True)
    st.markdown("Tip: use the Download CSV button to attach a report with your submission.")

# Build user skills list
user_skills = [normalize(s) for s in selected]
if extras:
    for s in extras.split(","):
        if s.strip():
            user_skills.append(normalize(s))

# Main interaction
if st.button("Suggest careers"):
    if not user_skills:
        st.warning("Please add at least one skill (select or type).")
    else:
        st.success(f"Analyzing for {len(user_skills)} skill(s)...")
        # Compute match scores
        results = []
        for career, data in career_map.items():
            req = [normalize(x) for x in data["skills"]]
            matched = sorted(list(set(user_skills) & set(req)))
            missing = sorted(list(set(req) - set(user_skills)))
            score = int(len(matched) / len(req) * 100)
            results.append({
                "career": career,
                "score": score,
                "matched": matched,
                "missing": missing,
                "resources": data["resources"]
            })

        results = sorted(results, key=lambda r: r["score"], reverse=True)

        # Show top suggestions
        st.header("Top career suggestions")
        cols = st.columns(3)
        for i, r in enumerate(results[:6]):
            with cols[i % 3]:
                st.subheader(f"{r['career']} — {r['score']}% match")
                st.markdown(f"**Matched:** {', '.join(r['matched']) if r['matched'] else '—'}")
                st.markdown(f"**Missing:** {', '.join(r['missing']) if r['missing'] else '—'}")
                with st.expander("Suggested resources"):
                    for res in r["resources"]:
                        st.markdown(f"- [{res['title']}]({res['url']})")

        # Gap analysis table
        st.header("Gap analysis — full list")
        df_rows = []
        for r in results:
            df_rows.append({
                "Career": r["career"],
                "Match %": r["score"],
                "Matched Skills": ", ".join(r["matched"]),
                "Missing Skills": ", ".join(r["missing"])
            })
        df = pd.DataFrame(df_rows)
        st.dataframe(df, use_container_width=True)

        # Download CSV
        if include_report:
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("Download report (CSV)", data=csv, file_name="career_report.csv", mime="text/csv")

        st.markdown("---")
        st.info("Tip: in your demo, show 1) input skills 2) top 3 careers 3) missing skills + one resource per missing skill.")

else:
    st.info("Enter skills in the sidebar and click **Suggest careers** to generate recommendations.")

# Footer
st.markdown("---")
st.caption("Prototype (static dataset). To make this dynamic: connect to learning APIs, user accounts, or an LLM for personalized text.")
