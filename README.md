# Resume-Job Match Analyzer

## Student Name
Claire Cavanaugh

## App Description
The Resume-Job Match Analyzer is a Streamlit web app that shows users how well their resume matches a job posting and what to change before they apply. Users upload or paste their resume, then choose from built-in sample job postings or paste their own. The app finds the most important keywords and recognized skills in the posting (including multi-word skills like "project management"), checks which ones appear in the resume, and calculates keyword, skills, and overall match scores. It explains the results, gives tailored next steps, compares the resume against several types of jobs to show the best fit, and lets users download a report.

## Intended Users
This app is intended for college students and recent graduates applying to internships and entry-level jobs, especially those sending many applications who want a fast way to tailor their resume to each posting and get past keyword-based applicant tracking systems (ATS).

## Current Features (Implemented)
- **Resume input:** upload a PDF or TXT file, paste text, or load a sample resume
- **Sample job postings:** 6 built-in postings (Data Analyst, Marketing, Consulting, Financial Analyst, Software Engineering, E-Discovery) selectable from a dropdown, or paste your own
- **Keyword match:** finds the most frequent meaningful words in the posting, with a slider (5–30 keywords) and a checkbox to filter generic job words
- **Skills match:** checks 70+ known skills, including multi-word phrases, grouped into Technical, Professional, and Business categories (filterable with a multiselect)
- **Overall match score** with metrics, a progress bar, and a color-coded rating
- **Keyword and skills breakdowns** showing what the resume has and is missing
- **Bar chart** of the top keywords in the posting
- **"What to Do Next" tips** based on the user's missing skills
- **Compare Jobs tab:** scores the resume against every sample job and shows the best fit and biggest gap
- **Sample Job Postings tab:** browse each posting and the skills it asks for
- **Downloadable results report** (.txt)
- Sidebar explaining ATS systems, how scoring works, and privacy

## Planned Features (Final Version)
- Treat related word forms as matches (e.g., "analyze" and "analysis")
- Suggest example bullet points for missing skills
- Highlight where keywords appear in the resume text
- Let users save multiple custom job postings to compare

## How to Run Locally
```
pip install -r requirements.txt
streamlit run app.py
```
