import re
from collections import Counter

import pandas as pd
import streamlit as st
from pypdf import PdfReader

# =====================================================================
# DATA
# =====================================================================

# Common words that don't tell us anything about a job's skills.
STOP_WORDS = {
    "a", "about", "above", "after", "all", "also", "an", "and", "any", "are",
    "as", "at", "be", "been", "being", "both", "but", "by", "can", "could",
    "do", "does", "each", "for", "from", "has", "have", "how", "if", "in",
    "into", "is", "it", "its", "may", "more", "most", "must", "not", "of",
    "on", "or", "other", "our", "out", "over", "own", "per", "should", "so",
    "such", "than", "that", "the", "their", "them", "then", "there", "these",
    "they", "this", "those", "through", "to", "under", "up", "us", "via",
    "was", "we", "were", "what", "when", "where", "which", "while", "who",
    "will", "with", "within", "would", "you", "your",
}

# Words that show up in almost every job posting but aren't real skills.
JOB_FILLER_WORDS = {
    "ability", "able", "candidate", "candidates", "company", "experience",
    "including", "job", "join", "looking", "opportunity", "position",
    "preferred", "required", "requirements", "responsibilities", "role",
    "seek", "seeking", "skills", "strong", "team", "work", "working",
    "year", "years", "intern", "internship", "summer", "help", "support",
    "students", "student", "currently", "pursuing", "degree", "related",
    "field", "new", "across", "ideal", "plus", "knowledge", "excellent",
}

# Known skills and multi-word phrases the app looks for, grouped by type.
SKILL_LIBRARY = {
    "Technical": [
        "python", "sql", "excel", "tableau", "power bi", "r", "java",
        "javascript", "html", "css", "git", "machine learning",
        "artificial intelligence", "data analysis", "data visualization",
        "data cleaning", "statistics", "financial modeling", "pivot tables",
        "salesforce", "google analytics", "powerpoint", "figma", "aws",
        "api", "dashboards", "forecasting", "budgeting", "seo",
    ],
    "Professional": [
        "communication", "leadership", "teamwork", "problem solving",
        "critical thinking", "project management", "time management",
        "attention to detail", "presentation", "public speaking",
        "client service", "customer service", "research", "writing",
        "collaboration", "organization", "negotiation", "stakeholder management",
        "adaptability", "creativity",
    ],
    "Business": [
        "consulting", "marketing", "social media", "content creation",
        "market research", "sales", "accounting", "finance", "operations",
        "supply chain", "strategy", "compliance", "risk management",
        "business development", "e-discovery", "due diligence", "auditing",
        "brand management", "crm", "valuation",
    ],
}

# Built-in sample job postings so users can try the app right away.
SAMPLE_JOBS = {
    "Data Analyst Intern": """Data Analyst Intern
We are seeking a Data Analyst Intern to support our analytics team. You will clean and analyze large datasets using SQL and Python, build dashboards in Tableau or Power BI, and present findings to stakeholders.
Responsibilities: Write SQL queries to pull data. Perform data cleaning and data analysis in Python and Excel. Build data visualization dashboards in Tableau. Present insights and recommendations to business teams. Support forecasting and reporting projects.
Qualifications: Pursuing a degree in business analytics, statistics, or a related field. Experience with SQL, Python, Excel (pivot tables), and Tableau. Strong communication, problem solving, and attention to detail.""",

    "Marketing Intern": """Marketing Intern
Join our marketing team to help grow our brand across social media and digital channels.
Responsibilities: Create content for social media platforms including Instagram, LinkedIn, and TikTok. Conduct market research on competitors and customer trends. Track campaign performance using Google Analytics. Assist with SEO, email campaigns, and brand management. Help prepare PowerPoint presentations for marketing meetings.
Qualifications: Pursuing a degree in marketing, communications, or business. Excellent writing and communication skills. Creativity, organization, and time management. Familiarity with Canva, Figma, or Adobe is a plus. Experience with social media content creation preferred.""",

    "Consulting Analyst": """Consulting Analyst
Our consulting practice is looking for an analyst to support client engagements across industries.
Responsibilities: Conduct research and market research to support client recommendations. Build financial models and analysis in Excel. Prepare PowerPoint presentations and client deliverables. Support project management and stakeholder management on client engagements. Participate in client meetings and present findings.
Qualifications: Degree in business, finance, economics, or a related field. Advanced Excel and PowerPoint skills. Strong problem solving, critical thinking, and communication. Ability to manage multiple projects with strong time management and attention to detail. Interest in consulting and strategy.""",

    "Financial Analyst Intern": """Financial Analyst Intern
We are hiring a Financial Analyst Intern to join our corporate finance team.
Responsibilities: Assist with budgeting, forecasting, and variance analysis. Build and maintain financial modeling templates in Excel. Prepare monthly reports and dashboards for leadership. Support valuation and due diligence for potential investments. Help with accounting reconciliations and auditing requests.
Qualifications: Pursuing a degree in finance, accounting, or economics. Strong Excel skills including pivot tables and financial modeling. Attention to detail, organization, and communication. Knowledge of Power BI or SQL is a plus.""",

    "Software Engineering Intern": """Software Engineering Intern
Join our engineering team to build features used by thousands of customers.
Responsibilities: Write clean code in Python, Java, or JavaScript. Build and test APIs and web features using HTML and CSS. Use Git for version control and participate in code reviews. Collaborate with designers and product managers. Deploy applications on AWS.
Qualifications: Pursuing a degree in computer science or a related field. Experience with Python or Java. Familiarity with Git, APIs, and cloud tools like AWS. Strong problem solving, teamwork, and collaboration skills. Interest in machine learning is a plus.""",

    "E-Discovery / Legal Tech Intern": """E-Discovery Consulting Intern
Our discovery consulting practice is seeking an intern to support litigation and investigations teams.
Responsibilities: Support e-discovery projects including data collection, processing, and review. Use Excel and SQL to track and analyze document data. Assist with compliance and risk management reviews. Prepare reports and PowerPoint presentations for client teams. Help with project management and client service on active matters.
Qualifications: Pursuing a degree in business, information systems, or a related field. Strong attention to detail, organization, and communication. Familiarity with Excel and data analysis. Interest in legal technology, compliance, or consulting. Ability to handle confidential information.""",
}

SAMPLE_RESUME = """Jordan Smith
Business Analytics Student | Fairfield, CT

EDUCATION
B.S. Business Analytics, Expected May 2027
Relevant Coursework: Statistics, Python Programming, Database Management, Marketing

EXPERIENCE
Operations Intern, Local Retail Company (Summer 2025)
- Used Excel pivot tables to analyze weekly sales data and identify trends
- Created PowerPoint presentations summarizing results for the store manager
- Improved inventory tracking process, reducing errors by 15%

Student Ambassador, University Admissions (2024 - Present)
- Lead campus tours for groups of 20+ prospective students
- Strong communication and public speaking with families and visitors

SKILLS
Excel, Python, PowerPoint, data analysis, research, teamwork, time management, organization
"""

PASTE_OWN = "✏️ Paste my own job description"


# =====================================================================
# HELPER FUNCTIONS
# =====================================================================

def get_words(text):
    """Turn text into a list of lowercase words (keeps terms like c++ or excel)."""
    return re.findall(r"[a-z][a-z0-9+#.\-]*[a-z0-9+#]|[a-z]", text.lower())


def get_top_keywords(job_text, how_many, ignore_filler):
    """Find the most frequent meaningful words in the job posting."""
    words_to_skip = STOP_WORDS | JOB_FILLER_WORDS if ignore_filler else STOP_WORDS
    words = [w for w in get_words(job_text) if w not in words_to_skip and len(w) > 2]
    return Counter(words).most_common(how_many)


def has_skill(text, skill):
    """Check if a skill (one word or a phrase) appears in the text as whole words."""
    pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
    return re.search(pattern, text.lower()) is not None


def find_skills(text):
    """Return a list of (skill, category) pairs found in the text."""
    found = []
    for category, skills in SKILL_LIBRARY.items():
        for skill in skills:
            if has_skill(text, skill):
                found.append((skill, category))
    return found


def keyword_score(resume_text, job_text, how_many=15, ignore_filler=True):
    """Return (score, matched keywords, missing keywords, top keywords)."""
    top_keywords = get_top_keywords(job_text, how_many, ignore_filler)
    resume_words = set(get_words(resume_text))
    matched = [w for w, c in top_keywords if w in resume_words]
    missing = [w for w, c in top_keywords if w not in resume_words]
    score = round(len(matched) / len(top_keywords) * 100) if top_keywords else 0
    return score, matched, missing, top_keywords


def skills_score(resume_text, job_text):
    """Return (score, matched skills, missing skills) using the skill library."""
    job_skills = find_skills(job_text)
    matched = [(s, c) for s, c in job_skills if has_skill(resume_text, s)]
    missing = [(s, c) for s, c in job_skills if not has_skill(resume_text, s)]
    score = round(len(matched) / len(job_skills) * 100) if job_skills else 0
    return score, matched, missing


def read_uploaded_resume(uploaded_file):
    """Read text from an uploaded PDF or TXT file."""
    if uploaded_file.name.lower().endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return uploaded_file.read().decode("utf-8", errors="ignore")


def rating_message(score):
    """Return a rating label and color for a score."""
    if score >= 75:
        return "Strong match", "green"
    if score >= 50:
        return "Decent match", "orange"
    return "Needs tailoring", "red"


def build_report(job_name, overall, kw_score, sk_score, matched_kw, missing_kw, matched_sk, missing_sk):
    """Create a plain-text report the user can download."""
    lines = [
        "RESUME-JOB MATCH REPORT",
        "=" * 40,
        f"Job: {job_name}",
        "",
        f"Overall match score: {overall}%  ({rating_message(overall)[0]})",
        f"Keyword match: {kw_score}%",
        f"Skills match: {sk_score}%",
        "",
        "KEYWORDS YOU HAVE:",
        ", ".join(matched_kw) or "None",
        "",
        "KEYWORDS YOU'RE MISSING:",
        ", ".join(missing_kw) or "None",
        "",
        "SKILLS YOU HAVE:",
        ", ".join(s for s, c in matched_sk) or "None",
        "",
        "SKILLS YOU'RE MISSING:",
        ", ".join(s for s, c in missing_sk) or "None",
        "",
        "TIP: Only add skills you actually have. Use the exact wording from the job posting.",
    ]
    return "\n".join(lines)


# Callbacks that fill in the text boxes when a button or dropdown is used.
def load_sample_resume():
    st.session_state.resume_text = SAMPLE_RESUME


def clear_resume():
    st.session_state.resume_text = ""


def load_selected_job():
    choice = st.session_state.job_choice
    st.session_state.job_text = "" if choice == PASTE_OWN else SAMPLE_JOBS[choice]


# =====================================================================
# PAGE SETUP
# =====================================================================

st.set_page_config(page_title="Resume-Job Match Analyzer", page_icon="📄", layout="wide")

st.session_state.setdefault("resume_text", "")
st.session_state.setdefault("job_text", "")

# ---------- Sidebar ----------
with st.sidebar:
    st.header("📄 About This App")
    st.write(
        "The **Resume-Job Match Analyzer** helps students and job seekers tailor "
        "their resume to a specific job posting before they apply."
    )
    st.subheader("Why this matters")
    st.write(
        "Many employers use **Applicant Tracking Systems (ATS)**, software that "
        "scans resumes for words from the job posting. If your resume doesn't use "
        "those words, it may be filtered out before a recruiter ever sees it."
    )
    st.subheader("How scoring works")
    st.markdown(
        "- **Keyword match:** the most frequent words in the posting that appear in your resume.\n"
        f"- **Skills match:** checks {sum(len(v) for v in SKILL_LIBRARY.values())} known skills, "
        "including phrases like *project management* and *data analysis*.\n"
        "- **Overall score:** the average of the two."
    )
    st.subheader("Privacy")
    st.write("Your resume is only used to calculate results. Nothing is saved or stored.")
    st.caption("Built with Python and Streamlit by Claire Cavanaugh")

# ---------- Header ----------
st.title("📄 Resume-Job Match Analyzer")
st.markdown("#### Find out how well your resume matches a job, and what to add before you apply.")
st.write(
    "Upload or paste your resume, pick a sample job or paste your own, and get a match score, "
    "a breakdown of the keywords and skills you have and are missing, and tips to improve. "
    "Use the **Compare Jobs** tab to see which type of role your resume fits best."
)

tab_analyze, tab_compare, tab_jobs = st.tabs(
    ["🔍 Analyze a Job", "📊 Compare Jobs", "💼 Sample Job Postings"]
)

# =====================================================================
# STEP 1: RESUME INPUT (shared by all tabs)
# =====================================================================

with tab_analyze:
    st.header("Step 1: Add Your Resume")
    st.write("Upload a PDF or TXT file, paste your resume text, or try the app with a sample resume.")

    uploaded = st.file_uploader(
        "Upload your resume (PDF or TXT)",
        type=["pdf", "txt"],
        help="The app reads the text from your file. Scanned image PDFs may not work.",
    )
    # Only read the file when a new one is uploaded, so edits below aren't overwritten.
    if uploaded is not None and st.session_state.get("last_upload") != uploaded.name:
        try:
            st.session_state.resume_text = read_uploaded_resume(uploaded)
            st.session_state.last_upload = uploaded.name
        except Exception:
            st.error("Sorry, that file couldn't be read. Try pasting your resume text instead.")
    if uploaded is not None and st.session_state.get("last_upload") == uploaded.name:
        st.success(f"Loaded **{uploaded.name}**. You can edit the text below if needed.")

    b1, b2, _ = st.columns([1, 1, 4])
    b1.button("Use sample resume", on_click=load_sample_resume, help="Fills in an example student resume")
    b2.button("Clear resume", on_click=clear_resume)

    st.text_area(
        "📃 Your resume text",
        key="resume_text",
        height=250,
        placeholder="Paste the text of your resume here...",
    )

resume_text = st.session_state.resume_text

# =====================================================================
# TAB 1: ANALYZE ONE JOB
# =====================================================================

with tab_analyze:
    st.header("Step 2: Choose a Job")
    st.selectbox(
        "Pick a sample job posting or paste your own",
        [PASTE_OWN] + list(SAMPLE_JOBS),
        key="job_choice",
        on_change=load_selected_job,
        help="Sample postings are realistic examples of common internship and entry-level roles.",
    )
    st.text_area(
        "💼 Job description",
        key="job_text",
        height=220,
        placeholder="Paste a job posting from LinkedIn, Handshake, or a company website...",
    )
    job_text = st.session_state.job_text
    job_name = st.session_state.job_choice if st.session_state.job_choice != PASTE_OWN else "Custom job posting"

    st.header("Step 3: Settings")
    s1, s2 = st.columns(2)
    with s1:
        num_keywords = st.slider(
            "Number of job keywords to check",
            min_value=5, max_value=30, value=15,
            help="Words are ranked by how often they appear in the posting.",
        )
        st.caption("Start with 15. Use 5–10 for a quick check or 20–30 for a deep dive.")
    with s2:
        ignore_filler = st.checkbox(
            "Ignore generic job-posting words",
            value=True,
            help="Skips words like 'team', 'experience', and 'required' that aren't real skills.",
        )
        show_categories = st.multiselect(
            "Skill categories to include",
            list(SKILL_LIBRARY),
            default=list(SKILL_LIBRARY),
            help="Choose which types of skills to show in the Skills Breakdown.",
        )

    st.divider()
    st.header("Step 4: Your Results")

    if not resume_text.strip() or not job_text.strip():
        st.info(
            "👆 Add your resume **and** choose or paste a job description to see your results. "
            "Short on time? Click **Use sample resume** and pick a sample job."
        )
    else:
        kw_score, matched_kw, missing_kw, top_keywords = keyword_score(
            resume_text, job_text, num_keywords, ignore_filler
        )
        sk_score, matched_sk, missing_sk = skills_score(resume_text, job_text)
        has_skills = bool(matched_sk or missing_sk)
        overall = round((kw_score + sk_score) / 2) if has_skills else kw_score
        label, color = rating_message(overall)

        # --- Scores ---
        st.subheader(f"🎯 Match Score for: {job_name}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Overall match", f"{overall}%", help="Average of keyword and skills match")
        c2.metric("Keyword match", f"{kw_score}%", help="Top job keywords found in your resume")
        c3.metric("Skills match", f"{sk_score}%" if has_skills else "N/A",
                  help="Known skills from the posting found in your resume")
        st.progress(overall / 100)
        st.markdown(f"**Rating:** :{color}[{label}]")
        st.caption("75%+ is strong, 50–74% is decent, and below 50% means your resume likely needs tailoring.")

        # --- Skills ---
        st.subheader("🧠 Skills Breakdown")
        st.write(
            "These are recognized skills (including multi-word phrases) that the job posting "
            "mentions, sorted by whether your resume includes them."
        )
        if not has_skills:
            st.write("No skills from the skill library were found in this posting.")
        else:
            skill_rows = [
                {"Skill": s, "Category": c, "In your resume?": "✅ Yes"} for s, c in matched_sk
            ] + [
                {"Skill": s, "Category": c, "In your resume?": "❌ No"} for s, c in missing_sk
            ]
            skill_df = pd.DataFrame(skill_rows)
            skill_df = skill_df[skill_df["Category"].isin(show_categories)]
            if skill_df.empty:
                st.write("No skills in the selected categories.")
            else:
                st.dataframe(skill_df, hide_index=True, width="stretch")

        # --- Keywords ---
        st.subheader("🔍 Keyword Breakdown")
        left, right = st.columns(2)
        with left:
            st.markdown(f"**✅ Keywords you have ({len(matched_kw)})**")
            st.caption("In both the job posting and your resume.")
            st.write(", ".join(matched_kw) or "None yet")
        with right:
            st.markdown(f"**❌ Keywords you're missing ({len(missing_kw)})**")
            st.caption("In the job posting but not your resume.")
            st.write(", ".join(missing_kw) or "None. Nice work!")

        st.subheader("📊 Top Keywords in the Job Posting")
        st.write("Longer bars mean the employer mentioned that word more often, so it likely matters more.")
        resume_words = set(get_words(resume_text))
        chart_data = pd.DataFrame(top_keywords, columns=["Keyword", "Times mentioned"])
        chart_data["In your resume?"] = chart_data["Keyword"].apply(
            lambda w: "Yes" if w in resume_words else "No"
        )
        st.bar_chart(chart_data, x="Keyword", y="Times mentioned", color="In your resume?", horizontal=True)

        # --- Next steps ---
        st.subheader("💡 What to Do Next")
        missing_priority = [s for s, c in missing_sk][:5] or missing_kw[:5]
        if missing_priority:
            st.markdown(
                f"- **Top items to consider adding:** {', '.join(missing_priority)}\n"
                "- If you have that skill, add the **exact wording** to a bullet point or your skills section.\n"
                "- Back it up with an example, e.g. *\"Used SQL to analyze 10,000+ sales records.\"*\n"
                "- Don't list skills you don't have. Interviewers will ask about them!\n"
                "- Re-run the check after editing to see your score improve."
            )
        else:
            st.markdown("- Your resume covers everything checked. Try raising the keyword slider for a deeper check.")

        # --- Download ---
        report = build_report(job_name, overall, kw_score, sk_score,
                              matched_kw, missing_kw, matched_sk, missing_sk)
        st.download_button(
            "📥 Download my results report",
            data=report,
            file_name="resume_match_report.txt",
            mime="text/plain",
            help="Saves your scores and keyword lists as a text file.",
        )

# =====================================================================
# TAB 2: COMPARE JOBS
# =====================================================================

with tab_compare:
    st.header("📊 Which Job Fits Your Resume Best?")
    st.write(
        "This tab scores your resume against **every sample job posting** at once (plus your own "
        "pasted job, if you added one), so you can see which types of roles you're best positioned for "
        "and where you'd need to build more skills."
    )

    if not resume_text.strip():
        st.info("Add your resume in the **Analyze a Job** tab first (or click *Use sample resume* there).")
    else:
        jobs_to_compare = dict(SAMPLE_JOBS)
        custom_job = st.session_state.job_text
        if custom_job.strip() and custom_job not in SAMPLE_JOBS.values():
            jobs_to_compare["Your pasted job"] = custom_job

        rows = []
        for name, text in jobs_to_compare.items():
            kw, _, _, _ = keyword_score(resume_text, text)
            sk, _, missing = skills_score(resume_text, text)
            overall_score = round((kw + sk) / 2)
            rows.append({
                "Job": name,
                "Overall match (%)": overall_score,
                "Keyword match (%)": kw,
                "Skills match (%)": sk,
                "Top missing skills": ", ".join(s for s, c in missing[:4]) or "None",
            })

        compare_df = pd.DataFrame(rows).sort_values("Overall match (%)", ascending=False)
        best = compare_df.iloc[0]
        worst = compare_df.iloc[-1]

        c1, c2 = st.columns(2)
        c1.success(f"**Best fit:** {best['Job']} ({best['Overall match (%)']}%)")
        c2.warning(f"**Biggest gap:** {worst['Job']} ({worst['Overall match (%)']}%)")

        st.bar_chart(compare_df, x="Job", y="Overall match (%)", horizontal=True)
        st.dataframe(compare_df, hide_index=True, width="stretch")
        st.caption(
            "Use the **Top missing skills** column to decide what to learn or highlight next. "
            "For full details on any job, select it in the Analyze a Job tab."
        )

# =====================================================================
# TAB 3: SAMPLE JOB POSTINGS
# =====================================================================

with tab_jobs:
    st.header("💼 Sample Job Postings")
    st.write(
        "These are example postings for common internship and entry-level roles. Use them to "
        "practice, or to see what skills employers in each field usually ask for. To analyze one, "
        "select it in the **Analyze a Job** tab."
    )
    for name, text in SAMPLE_JOBS.items():
        with st.expander(name):
            st.text(text)
            skills_in_job = find_skills(text)
            st.markdown("**Skills this job asks for:** " + ", ".join(s for s, c in skills_in_job))

st.divider()
st.caption(
    "Note: This tool checks for exact words, so 'analyze' and 'analysis' count as different words. "
    "Use it as a guide alongside your own judgment."
)
