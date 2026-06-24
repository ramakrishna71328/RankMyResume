import streamlit as st
import pandas as pd

from utils.resume_parser import extract_text_from_pdf
from utils.skill_extractor import extract_skills
from utils.scorer import rule_based_score, ml_score

st.set_page_config(page_title="Rank My Resume", layout="centered")

# =============================
# USER AUTH STORAGE (SESSION)
# =============================
if "users" not in st.session_state:
    st.session_state.users = {}  # {username: password}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if not st.session_state.logged_in:
    st.title("🔐 Login / Signup – Rank My Resume")

    tab1, tab2 = st.tabs(["🔑 Login", "📝 Sign Up"])

    # -----------------------------
    # LOGIN TAB
    # -----------------------------
    with tab1:
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login"):
            login_user = login_user.strip()
            login_pass = login_pass.strip()

            if login_user in st.session_state.users and \
               st.session_state.users[login_user] == login_pass:
                st.session_state.logged_in = True
                st.session_state.current_user = login_user
                st.session_state.step = 1
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password")

    # -----------------------------
    # SIGNUP TAB
    # -----------------------------
    with tab2:
        new_user = st.text_input("Create Username", key="signup_user")
        new_pass = st.text_input("Create Password", type="password", key="signup_pass")

        if st.button("Sign Up"):
            new_user = new_user.strip()
            new_pass = new_pass.strip()

            if not new_user or not new_pass:
                st.warning("Username and password cannot be empty")
            elif new_user in st.session_state.users:
                st.error("Username already exists")
            else:
                st.session_state.users[new_user] = new_pass
                st.success("Account created successfully! You can now log in.")

    # ⛔ STOP EVERYTHING ELSE
    st.stop()
# =============================
# USER LOGGED IN → MAIN APP
# =============================

if "step" not in st.session_state:
    st.session_state.step = 1

#st.title("🧑‍💼 Rank My Resume – Recruiter Mode")
st.write(f"Logged in as: **{st.session_state.current_user}**")

if st.button("🚪 Logout"):
    st.session_state.clear()
    st.rerun()

# if "step" not in st.session_state:
#     st.session_state.step = 1

# =============================
# 4️⃣ HEADER 
# =============================



st.title("🧑‍💼 Rank My Resume – Recruiter Mode")
st.write("Step-by-step resume ranking system")

st.divider()
# -----------------------------
# Progress Bar + Step Indicator
# -----------------------------
TOTAL_STEPS = 4

current_step = st.session_state.step
progress = current_step / TOTAL_STEPS

step_titles = {
    1: "Upload Resumes",
    2: "Job Description",
    3: "Skill Analysis",
    4: "Resume Ranking"
}

st.markdown(
    f"### 🔢 Step {current_step} of {TOTAL_STEPS} — {step_titles[current_step]}"
)

st.progress(progress)

# -----------------------------
# STEP 1: Upload Resumes
# -----------------------------
if st.session_state.step == 1:
    st.subheader("Step 1️⃣: Upload Resumes")

    uploaded_files = st.file_uploader(
        "Upload multiple resumes (PDF)",
        type="pdf",
        accept_multiple_files=True
    )

    if uploaded_files:
        st.session_state.resumes = uploaded_files
        st.success(f"{len(uploaded_files)} resumes uploaded")

        if st.button("➡️ Next"):
            st.session_state.step = 2
    else:
        st.info("Please upload resumes to continue")

# -----------------------------
# STEP 2: Job Description
# -----------------------------
elif st.session_state.step == 2:
    st.subheader("Step 2️⃣: Job Description")

    job_desc = st.text_area("Paste job description here", height=250)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("⬅️ Back"):
            st.session_state.step = 1

    with col2:
        if job_desc.strip():
            st.session_state.job_description = job_desc
            if st.button("➡️ Next"):
                st.session_state.step = 3
        else:
            st.warning("Enter job description to continue")

# -----------------------------
# STEP 3: Skill Analysis
# -----------------------------
elif st.session_state.step == 3:
    st.subheader("Step 3️⃣: Skill Analysis")

    job_skills = extract_skills(st.session_state.job_description)
    st.write("🔹 Job Skills:", job_skills)

    resume_data = []

    for file in st.session_state.resumes:
        text = extract_text_from_pdf(file)
        skills = extract_skills(text)
        resume_data.append({
            "name": file.name,
            "skills": skills
        })

    st.session_state.resume_data = resume_data
    st.success("Skills extracted successfully")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("⬅️ Back"):
            st.session_state.step = 2

    with col2:
        if st.button("➡️ Next"):
            st.session_state.step = 4

# -----------------------------
# STEP 4: Resume Ranking
# -----------------------------
elif st.session_state.step == 4:
    st.subheader("Step 4️⃣: Resume Ranking & Detailed Analysis")

    job_skills = extract_skills(st.session_state.job_description)
    results = []
    detailed_results = []

    for r in st.session_state.resume_data:
        rule = rule_based_score(r["skills"], job_skills)
        ml = ml_score(r["skills"], job_skills)
        final = round(0.6 * rule + 0.4 * ml, 2)

        matched = list(set(r["skills"]) & set(job_skills))
        missing = list(set(job_skills) - set(r["skills"]))

        verdict = (
            "Highly Suitable" if final >= 80
            else "Moderately Suitable" if final >= 60
            else "Low Match"
        )

        # Improvement suggestions
        if missing:
            improve_text = (
                "Add experience, projects, or certifications related to: "
                + ", ".join(missing)
            )
        else:
            improve_text = "Profile matches job requirements well. No major improvements needed."

        # Compact table (ranking)
        results.append({
            "Candidate": r["name"],
            "Rule Score (%)": rule,
            "ML Score (%)": ml,
            "Final Score (%)": final,
            "Verdict": verdict
        })

        # Detailed explanation (next slide)
        detailed_results.append({
            "Candidate": r["name"],
            "Matched Skills": ", ".join(matched),
            "Missing Skills": ", ".join(missing),
            "What to Improve": improve_text
        })

    # -----------------------------
    # SECTION A: Ranking Table
    # -----------------------------
    df_rank = pd.DataFrame(results).sort_values("Final Score (%)", ascending=False)

    st.subheader("🏆 Candidate Ranking Table")
    st.dataframe(df_rank, use_container_width=True)

    st.success(
        f"🥇 Top Candidate: {df_rank.iloc[0]['Candidate']} "
        f"({df_rank.iloc[0]['Final Score (%)']}%)"
    )

    # -----------------------------
    # SECTION B: Detailed Analysis (Next Slide Style)
    # -----------------------------
    st.divider()
    st.subheader("📘 Detailed Resume Analysis & Improvement Suggestions")

    df_details = pd.DataFrame(detailed_results)

    for _, row in df_details.iterrows():
        with st.expander(f"📄 {row['Candidate']} – Detailed Report"):
            st.write("✅ **Matched Skills:**")
            st.write(row["Matched Skills"] if row["Matched Skills"] else "None")

            st.write("❌ **Missing Skills:**")
            st.write(row["Missing Skills"] if row["Missing Skills"] else "None")

            st.write("🛠 **What to Improve:**")
            st.info(row["What to Improve"])

    if st.button("🔄 Start Over"):
        st.session_state.clear()
        st.session_state.step = 1
