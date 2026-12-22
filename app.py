import os
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st 

from resume_evaluation import (
    extract_job,
    final_score,
    parse_resume,
    read_resume,
)


st.set_page_config(
    page_title="Resume Evaluator",
    page_icon=":clipboard:",
    layout="wide",
)

st.title("Resume Evaluation")
st.caption("Compare one or more resumes against a job description.")

with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input(
        "Groq API key",
        type="password",
        value=os.getenv("GROQ_API_KEY", ""),
        help="Set GROQ_API_KEY in your environment or enter it here.",
    )
    if api_key:
        os.environ["GROQ_API_KEY"] = api_key

    st.divider()
    st.write("Upload PDF or DOCX resumes.")

job_description = st.text_area(
    "Job description",
    height=280,
    placeholder="Paste the complete job description here...",
)

uploaded_files = st.file_uploader(
    "Candidate resumes",
    type=["pdf", "docx"],
    accept_multiple_files=True,
)

evaluate = st.button(
    "Evaluate resumes",
    type="primary",
    disabled=not job_description.strip() or not uploaded_files,
)

if evaluate:
    if not os.getenv("GROQ_API_KEY"):
        st.error("Please provide a Groq API key.")
        st.stop()

    try:
        with st.spinner("Extracting job requirements..."):
            job = extract_job(job_description)

        results = []

        progress = st.progress(0, text="Evaluating resumes...")
        for index, uploaded_file in enumerate(uploaded_files):
            progress.progress(
                index / len(uploaded_files),
                text=f"Evaluating {uploaded_file.name}...",
            )

            suffix = os.path.splitext(uploaded_file.name)[1].lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                temp_file.write(uploaded_file.getvalue())
                temp_path = temp_file.name

            try:
                resume_text = read_resume(Path(temp_path))
                if not resume_text or not resume_text.strip():
                    raise ValueError("No readable text found in this resume")
                parsed_resume = parse_resume(resume_text)
                score = final_score(job, parsed_resume)
                results.append({
                    "Rank": 0,
                    "Candidate": parsed_resume.name or uploaded_file.name,
                    "Source file": uploaded_file.name,
                    "Match score": round(score.score, 1),
                    "Details": score.details,
                })
            except Exception as exc:
                st.warning(f"{uploaded_file.name}: {exc}")
            finally:
                os.unlink(temp_path)

        progress.progress(1.0, text="Evaluation complete")
        results.sort(key=lambda item: item["Match score"], reverse=True)
        for rank, result in enumerate(results, start=1):
            result["Rank"] = rank

        st.subheader("Ranking")
        table_rows = [
            {key: value for key, value in result.items() if key != "Details"}
            for result in results
        ]
        st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)

        st.subheader("Candidate details")
        for result in results:
            with st.expander(
                f"{result['Rank']}. {result['Candidate']} - {result['Match score']}%",
                expanded=result["Rank"] == 1,
            ):
                st.metric("Match score", f"{result['Match score']}%")
                st.progress(min(max(result["Match score"] / 100, 0.0), 1.0))
                st.json(result["Details"])

        st.subheader("Extracted job requirements")
        st.json(job.model_dump())

    except Exception as exc:
        st.error(f"Evaluation failed: {exc}")
