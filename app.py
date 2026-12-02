import re
from collections import Counter

import pandas as pd
import streamlit as st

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
    "preferred", "required", "seek", "seeking", "requirements", "responsibilities", "role",
    "skills", "strong", "team", "work", "working", "year", "years",
}


def get_words(text):
    """Turn text into a list of lowercase words (keeps terms like c++ or excel)."""
    return re.findall(r"[a-z][a-z0-9+#.\-]*[a-z0-9+#]|[a-z]", text.lower())


def get_top_keywords(job_text, how_many, ignore_filler):
    """Find the most frequent meaningful words in the job posting."""
    words_to_skip = STOP_WORDS | JOB_FILLER_WORDS if ignore_filler else STOP_WORDS
    words = [w for w in get_words(job_text) if w not in words_to_skip and len(w) > 2]
    return Counter(words).most_common(how_many)



# ---------- Page setup ----------
st.set_page_config(page_title="Resume-Job Match Analyzer", page_icon="📄", layout="wide")

# ---------- Sidebar: about the app ----------
with st.sidebar:
    st.header("📄 About This App")
    st.write(
        "The **Resume-Job Match Analyzer** helps students and job seekers tailor "
        "their resume to a specific job posting before they apply."
    )

    st.subheader("Why keywords matter")
    st.write(
        "Many employers use **Applicant Tracking Systems (ATS)**, software that "
        "scans resumes for words from the job posting. If your resume doesn't use "
        "those words, it may be filtered out before a recruiter ever sees it."
    )

    st.subheader("How the score is calculated")
    st.write(
        "1. The app finds the most frequently used words in the job posting.\n"
        "2. It removes common words like *the* and *and* (and, if you choose, "
        "generic job words like *team* and *experience*).\n"
        "3. It checks whether each remaining keyword appears in your resume.\n"
        "4. **Match score = keywords found ÷ keywords checked × 100**"
    )

    st.subheader("Privacy")
    st.write("Your text is only used to calculate your results. Nothing is saved or stored.")

    st.caption("Built with Python and Streamlit by Claire Cavanaugh")

# ---------- Header ----------
st.title("📄 Resume-Job Match Analyzer")
st.markdown(
    "#### Find out how well your resume matches a job posting, and what to add before you apply."
)
st.write(
    "Applying to internships and entry-level jobs often means sending the same resume "
    "everywhere. This tool compares your resume against a specific job description, pulls "
    "out the keywords the employer cares about most, and shows you which ones you already "
    "have and which ones you're missing, so you can tailor your resume in minutes."
)

with st.expander("📝 How to use this app", expanded=True):
    st.markdown(
        "1. **Paste your resume** into the left box. Copy the text straight from your Word doc or PDF.\n"
        "2. **Paste the job description** into the right box. Include the responsibilities "
        "and qualifications sections, since that's where the important keywords are.\n"
        "3. **Adjust the settings** to choose how many keywords to check and whether to "
        "ignore generic job words.\n"
        "4. **Review your results**: your match score, the keywords you have and are "
        "missing, and a chart of the most important terms."
    )

# ---------- Inputs ----------
st.header("Step 1: Enter Your Information")
col1, col2 = st.columns(2)

with col1:
    resume_text = st.text_area(
        "📃 Your resume",
        height=300,
        placeholder="Example: Business student with experience in Excel, data analysis, "
        "and client communication...",
        help="Paste the full text of your resume. Formatting doesn't matter, only the words.",
    )
    if resume_text.strip():
        st.caption(f"Word count: {len(resume_text.split())}")

with col2:
    job_text = st.text_area(
        "💼 Job description",
        height=300,
        placeholder="Example: We are looking for an analyst with experience in SQL, "
        "Tableau, and Python...",
        help="Paste the full job posting from LinkedIn, Handshake, or a company website.",
    )
    if job_text.strip():
        st.caption(f"Word count: {len(job_text.split())}")

st.header("Step 2: Choose Your Settings")
set1, set2 = st.columns(2)

with set1:
    num_keywords = st.slider(
        "Number of job keywords to check",
        min_value=5,
        max_value=30,
        value=15,
        help="The app ranks words by how often they appear in the job posting. "
        "A lower number focuses on only the most important terms; a higher number "
        "gives a more detailed check.",
    )
    st.caption("Tip: Start with 15. Use 5–10 for a quick check or 20–30 for a deep dive.")

with set2:
    ignore_filler = st.checkbox(
        "Ignore generic job-posting words",
        value=True,
        help="Words like 'team', 'experience', 'role', and 'required' appear in almost "
        "every posting but aren't real skills. Leave this checked for more useful results.",
    )
    st.caption(
        "When checked, words like *team*, *experience*, and *responsibilities* are "
        "skipped so the results focus on actual skills."
    )

# ---------- Results ----------
st.divider()
st.header("Step 3: Your Results")

if not resume_text.strip() or not job_text.strip():
    st.info(
        "👆 Paste your resume **and** a job description above to see your results. "
        "Your match score, keyword lists, and chart will appear here."
    )
else:
    top_keywords = get_top_keywords(job_text, num_keywords, ignore_filler)
    resume_words = set(get_words(resume_text))

    matched = [word for word, count in top_keywords if word in resume_words]
    missing = [word for word, count in top_keywords if word not in resume_words]

    if not top_keywords:
        st.warning(
            "No keywords were found in the job description. Try pasting the full posting, "
            "including the qualifications section."
        )
    else:
        score = round(len(matched) / len(top_keywords) * 100)

        # Match score
        st.subheader("🎯 Match Score")
        m1, m2, m3 = st.columns(3)
        m1.metric("Overall match", f"{score}%", help="Share of the top job keywords found in your resume")
        m2.metric("Keywords found", len(matched))
        m3.metric("Keywords missing", len(missing))
        st.progress(score / 100)

        if score >= 75:
            st.success(
                "**Strong match!** Your resume already uses most of the employer's key terms. "
                "Double-check that the missing ones aren't skills you actually have."
            )
        elif score >= 50:
            st.warning(
                "**Decent match.** You cover about half of the key terms. Adding a few of the "
                "missing keywords where they honestly apply could help you get past ATS filters."
            )
        else:
            st.error(
                "**Low match.** Your resume isn't using much of this posting's language. "
                "Consider tailoring your bullet points to reflect the skills listed below."
            )
        st.caption(
            "How to read this score: 75% and above is strong, 50–74% is decent, and below 50% "
            "means your resume likely needs tailoring for this job."
        )

        # Keyword lists
        st.subheader("🔍 Keyword Breakdown")
        left, right = st.columns(2)
        with left:
            st.markdown(f"**✅ Keywords you have ({len(matched)})**")
            st.caption("These appear in both the job posting and your resume. Keep them!")
            st.write(", ".join(matched) if matched else "None yet")
        with right:
            st.markdown(f"**❌ Keywords you're missing ({len(missing)})**")
            st.caption("These appear in the job posting but not in your resume.")
            st.write(", ".join(missing) if missing else "None. Nice work!")

        # Chart
        st.subheader("📊 Top Keywords in the Job Posting")
        st.write(
            "This chart shows the most frequently mentioned words in the job posting. "
            "Longer bars mean the employer mentioned that word more often, which usually "
            "means it matters more. Colors show whether each word is in your resume."
        )
        chart_data = pd.DataFrame(top_keywords, columns=["Keyword", "Times mentioned"])
        chart_data["In your resume?"] = chart_data["Keyword"].apply(
            lambda word: "Yes" if word in resume_words else "No"
        )
        st.bar_chart(
            chart_data,
            x="Keyword",
            y="Times mentioned",
            color="In your resume?",
            horizontal=True,
        )

        with st.expander("View the full keyword table"):
            st.dataframe(chart_data, hide_index=True, width="stretch")

        # Next steps
        st.subheader("💡 What to Do Next")
        if missing:
            st.markdown(
                f"- Look at your missing keywords, especially the top ones: **{', '.join(missing[:5])}**.\n"
                "- If you have that skill or experience, add the exact word to a bullet point, "
                "your skills section, or your summary.\n"
                "- Don't add keywords for skills you don't have. Interviewers will ask about them!\n"
                "- Run the check again after editing to see your score improve."
            )
        else:
            st.markdown(
                "- Your resume covers every keyword checked. Try raising the slider to check more terms.\n"
                "- Make sure your strongest matches appear near the top of your resume."
            )

st.divider()
st.caption(
    "Note: This tool checks for exact word matches, so 'analyze' and 'analysis' are treated "
    "as different words. Use it as a guide alongside your own judgment."
)
