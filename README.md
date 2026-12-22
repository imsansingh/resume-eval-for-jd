# Resume Evaluator

A Streamlit app that compares one or more resumes with a job description. It
extracts candidate and job information, calculates an AI-generated match score,
and displays candidates in ranked order.

## Features

- Accepts PDF and DOCX resumes.
- Extracts job requirements and resume details using the Groq API.
- Displays ranked match scores, evaluation details, and extracted job criteria.
- Supports multiple resume uploads in one evaluation.

## Requirements

- Python 3.11 or newer
- A Groq API key

## Installation

Clone the repository and change into its directory:

```powershell
git clone https://github.com/imsansingh/resume-eval-for-jd.git
cd resume-eval-for-jd
```

Install the dependencies with pip:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Alternatively, if you use [uv](https://docs.astral.sh/uv/):

```powershell
uv sync
```

## Configure the API key

Set the key in PowerShell before starting the app:

```powershell
$env:GROQ_API_KEY="your-groq-api-key"
```

Alternatively, enter the key in the app's sidebar when prompted. Keep API keys
private. Do not commit `.env` files or API keys to GitHub.

## Run the app

From the project directory, start Streamlit:

```powershell
streamlit run app.py
```

With uv:

```powershell
uv run streamlit run app.py
```

Streamlit opens the app in your browser. Paste a job description, upload one or
more PDF or DOCX resumes, and select **Evaluate resumes**.

## How evaluation works

The app first extracts structured requirements from the job description. For
each uploaded resume, it extracts candidate information and compares it with
those requirements through the Groq API. Results are ordered by the returned
match score, with additional details available for each candidate.

Scores are AI-generated estimates and should be reviewed by a person. Do not use
them as the sole basis for hiring decisions. Resume contents are sent to the
Groq API for processing; only upload resumes you are authorized to process.
