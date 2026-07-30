import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from report_generator import generate_report
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI Resume Intelligence System",
    layout="wide"
)

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)

if "reports" not in st.session_state:
    st.session_state["reports"] = {}

st.title("AI Resume Intelligence System")
st.subheader("AI-powered Resume Screening Dashboard")

tab1, tab2 = st.tabs(["Upload Resume", "Find Candidates"])

with tab1:
    st.header("Upload Candidate Resume")

    uploaded_file = st.file_uploader(
        "Upload Resume PDF",
        type=["pdf"]
    )

    if uploaded_file and st.button("Analyze Resume"):
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file,
                "application/pdf"
            )
        }

        with st.spinner("Processing resume..."):
            try:

                response = requests.post(
                    f"{API_URL}/extract-info",
                    files=files,
                    timeout=60
                )

            except requests.exceptions.ConnectionError:

                import logging

                logging.error(
                    "Backend connection failed"
                )

                st.error(
                    "⚠️ Backend service is not running."
                )

                st.stop()

        if response.status_code == 200:
            data = response.json()
            info = data["resume_info"]

            st.success("Resume processed successfully")

            st.write(f"**Name:** {info['name']}")
            st.write(f"**Email:** {info['email']}")
            st.write(f"**Phone:** {info['phone']}")
            st.write("**Skills:**")
            st.write(", ".join(info["skills"]))

with tab2:
    st.header("Candidate Matching")

    job_description = st.text_area(
        "Enter Job Description",
        height=200
    )

    if st.button("Find Best Candidates"):

        if job_description:

            with st.spinner("Searching candidates..."):

                try:

                    response = requests.post(
                        f"{API_URL}/match-job",
                        json={
                            "description": job_description
                        },
                        timeout=60
                    )

                except requests.exceptions.ConnectionError:

                    import logging

                    logging.error(
                        "Backend connection failed"
                    )

                    st.error(
                        "⚠️ Backend service is not running."
                    )

                    st.stop()

            if response.status_code == 200:

                st.session_state["match_results"] = response.json()

        else:
            st.warning("Please enter a job description")


    if "match_results" in st.session_state:

        results = st.session_state["match_results"]

        st.success(
            f"{len(results)} candidates found"
        )

        total_candidates = len(results)

        average_score = round(
            sum(
                c["match_score"]
                for c in results
            ) / total_candidates,
            2
        )

        best_candidate = max(
            results,
            key=lambda x: x["match_score"]
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Candidates",
                total_candidates
            )

        with col2:
            st.metric(
                "Average Match Score",
                f"{average_score}%"
            )

        with col3:
            st.metric(
                "Best Match",
                f"{best_candidate['match_score']}%"
            )

            st.subheader("Top Candidate")

            st.info(
                f"""
            🥇 {best_candidate['name']}

            Match Score:
            {best_candidate['match_score']}%

            Matched Skills:
            {', '.join(best_candidate['matched_skills'])}
            """
            )
        
        st.subheader(
            "Most Common Missing Skills"
        )

        missing_skill_count = {}

        for candidate in results:

            for skill in candidate["missing_skills"]:

                if skill in missing_skill_count:
                    missing_skill_count[skill] += 1
                else:
                    missing_skill_count[skill] = 1


        if missing_skill_count:

            skill_gap_df = pd.DataFrame(
                {
                    "Skill": list(
                        missing_skill_count.keys()
                    ),
                    "Candidates": list(
                        missing_skill_count.values()
                    )
                }
            )

            skill_gap_df = skill_gap_df.sort_values(
                by="Candidates",
                ascending=False
            )


            gap_fig = px.bar(
                skill_gap_df,
                x="Candidates",
                y="Skill",
                orientation="h",
                title="Most Common Skill Gaps"
            )


            st.plotly_chart(
                gap_fig,
                width="stretch"
            )

        else:

            st.success(
                "No major skill gaps identified"
            )

        st.subheader("Candidate Comparison")

        comparison_data = []

        for candidate in results:
            comparison_data.append(
                {
                    "Candidate": candidate["name"],
                    "Match Score (%)": candidate["match_score"],
                    "Matched Skills": ", ".join(
                        candidate["matched_skills"]
                    ),
                    "Missing Skills": ", ".join(
                        candidate["missing_skills"]
                    )
                }
            )

        comparison_df = pd.DataFrame(comparison_data)

        st.dataframe(
            comparison_df,
            width="stretch"
        )

        st.subheader("Candidate Ranking")

        chart_data = pd.DataFrame(
            {
                "Candidate": [
                    c["name"] for c in results
                ],
                "Match Score": [
                    c["match_score"] for c in results
                ]
            }
        )

        fig = px.bar(
            chart_data,
            x="Match Score",
            y="Candidate",
            orientation="h"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.subheader("Candidate Details")

        for candidate in results:

            rank = (
                sorted(
                    results,
                    key=lambda x: x["match_score"],
                    reverse=True
                ).index(candidate) + 1
            )
            candidate_id = candidate["resume_id"]
            report_key = f"pdf_{candidate_id}"

            badge = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else "👤"

            with st.expander(
                f"{badge} Rank #{rank} - {candidate['name']} ({candidate['match_score']}%)"
            ):

                st.metric(
                    "Match Score",
                    f"{candidate['match_score']}%"
                )

                if candidate["match_score"] >= 80:

                    st.success(
                        "⭐ Strong Candidate"
                    )

                elif candidate["match_score"] >= 60:

                    st.warning(
                        "⚡ Moderate Candidate"
                    )

                else:

                    st.error(
                        "⚠️ Low Match Candidate"
                    )

                skill_data = pd.DataFrame(
                    {
                        "Category": [
                            "Matched Skills",
                            "Missing Skills"
                        ],
                        "Count": [
                            len(candidate["matched_skills"]),
                            len(candidate["missing_skills"])
                        ]
                    }
                )

                skill_fig = px.pie(
                    skill_data,
                    names="Category",
                    values="Count"
                )

                st.plotly_chart(
                    skill_fig,
                    width="stretch"
                )

                st.write("**Skills:**")
                st.write(candidate["skills"])

                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Matched Skills**")

                    if candidate["matched_skills"]:
                        st.success(
                            "\n".join(
                                [
                                    "🟢 " + x
                                    for x in candidate["matched_skills"]
                                ]
                            )
                        )

                with col2:
                    st.write("**Missing Skills**")

                    if candidate["missing_skills"]:
                        st.error(
                            "\n".join(
                                [
                                    "🔴 " + x
                                    for x in candidate["missing_skills"]
                                ]
                            )
                        )

                st.write("**AI Recruiter Analysis**")

                st.info(
                    candidate["ai_analysis"]
                )

                if st.button(
                    "Generate AI Report",
                    key=f"generate_{candidate_id}"
                ):

                    st.session_state["reports"][report_key] = generate_report(
                        candidate
                    )

            if report_key in st.session_state["reports"]:

                st.download_button(
                    label=f"Download {candidate['name']} Report",
                    data=st.session_state["reports"][report_key],
                    file_name=f"{candidate['name']}_AI_Report.pdf",
                    mime="application/pdf",
                    key=f"download_{candidate_id}"
                )