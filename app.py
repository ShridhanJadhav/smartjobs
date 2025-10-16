import streamlit as st
import pandas as pd
import uuid
from datetime import datetime, timedelta
import os

# --- Page config ---
st.set_page_config(page_title="SmartJobs", layout="wide")

# --- Hide Streamlit menu ---
st.markdown("<style>#MainMenu {visibility: hidden;} footer {visibility: hidden;}</style>", unsafe_allow_html=True)

# --- Files ---
users_file = "users.csv"
jobs_file = "jobs.csv"

# --- Load users CSV ---
if os.path.exists(users_file):
    users_df = pd.read_csv(users_file, dtype=str).fillna("")
else:
    users_df = pd.DataFrame(columns=["username","password","referral_id","signup_date","trial_end","free_month_unlocked","is_admin"])
if 'is_admin' not in users_df.columns:
    users_df['is_admin'] = "False"

# --- Load jobs CSV ---
if os.path.exists(jobs_file):
    jobs_df = pd.read_csv(jobs_file)
else:
    jobs_df = pd.DataFrame(columns=["Role","Company","Location","Type","Skills","Apply Link"])

# --- Session state ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'is_admin' not in st.session_state:
    st.session_state.is_admin = False
if 'username' not in st.session_state:
    st.session_state.username = ""

# --- LOGIN / SIGNUP ---
if not st.session_state.logged_in:
    st.markdown("<h1 style='text-align:center; color: #007bff;'>SmartJobs - Data Roles</h1>", unsafe_allow_html=True)
    st.markdown("<h4 style='text-align:center;'>Find Data Jobs, Apply Easily!</h4>", unsafe_allow_html=True)

    st.write("")  # spacing
    container = st.container()
    with container:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        col1, col2 = st.columns(2)
        signup_btn = col1.button("Signup")
        login_btn = col2.button("Login")

        # --- Signup ---
        if signup_btn:
            username_clean = username.strip().lower()
            password_clean = password.strip()
            users_df['username'] = users_df['username'].str.strip().str.lower()
            if username_clean in users_df['username'].values:
                st.warning("⚠️ Username already exists!")
            else:
                referral_id = str(uuid.uuid4())[:8]
                signup_date = datetime.now()
                trial_end = signup_date + timedelta(days=8)
                new_user = pd.DataFrame([{
                    "username": username_clean,
                    "password": password_clean,
                    "referral_id": referral_id,
                    "signup_date": signup_date.strftime("%Y-%m-%d %H:%M:%S"),
                    "trial_end": trial_end.strftime("%Y-%m-%d %H:%M:%S"),
                    "free_month_unlocked": "False",
                    "is_admin": "False"
                }])
                users_df = pd.concat([users_df, new_user], ignore_index=True)
                users_df.to_csv(users_file, index=False)
                st.success(f"✅ Signup successful! Referral ID: {referral_id}")
                st.info(f"🎁 8-day trial ends on {trial_end.strftime('%Y-%m-%d')}")

        # --- Login ---
        if login_btn:
            username_clean = username.strip().lower()
            password_clean = password.strip()
            users_df['username'] = users_df['username'].astype(str).str.strip().str.lower()
            users_df['password'] = users_df['password'].astype(str).str.strip()
            user = users_df[(users_df['username']==username_clean) & (users_df['password']==password_clean)]
            if not user.empty:
                st.session_state.logged_in = True
                st.session_state.username = username_clean
                st.session_state.is_admin = user['is_admin'].values[0] == "True"
                st.success(f"🎉 Welcome {username_clean}!")
                st.experimental_rerun()
            else:
                st.error("❌ Incorrect username or password.")

# --- JOB LISTINGS & ADMIN ---
if st.session_state.logged_in:
    st.markdown(f"<h2>💼 Welcome {st.session_state.username} - Job Listings</h2>", unsafe_allow_html=True)

    # --- Filters in one line ---
    col1, col2, col3 = st.columns(3)
    with col1:
        role_filter = st.selectbox("Filter by Role", ["All"] + sorted(jobs_df['Role'].dropna().unique()))
    with col2:
        type_filter = st.selectbox("Filter by Type", ["All"] + sorted(jobs_df['Type'].dropna().unique()))
    with col3:
        location_filter = st.selectbox("Filter by Location", ["All"] + sorted(jobs_df['Location'].dropna().unique()))

    filtered_jobs = jobs_df.copy()
    if role_filter != "All":
        filtered_jobs = filtered_jobs[filtered_jobs['Role']==role_filter]
    if type_filter != "All":
        filtered_jobs = filtered_jobs[filtered_jobs['Type']==type_filter]
    if location_filter != "All":
        filtered_jobs = filtered_jobs[filtered_jobs['Location']==location_filter]

    # --- Job Cards ---
    if not filtered_jobs.empty:
        n_cols = 3
        for i in range(0, len(filtered_jobs), n_cols):
            cols = st.columns(n_cols)
            for j, (_, row) in enumerate(filtered_jobs.iloc[i:i+n_cols].iterrows()):
                with cols[j]:
                    st.markdown(f"""
                        <div style='background:#f9f9f9; padding:20px; border-radius:12px; margin-bottom:15px; box-shadow:0 2px 6px rgba(0,0,0,0.1);'>
                            <h4 style='color:#007bff;'>{row['Role']}</h4>
                            <p>🏢 {row['Company']}</p>
                            <p>📍 {row['Location']}</p>
                            <p>💼 {row['Type']}</p>
                            <p>🧠 {row['Skills']}</p>
                            <a href="{row['Apply Link']}" target="_blank">
                                <button style='background:#007bff;color:white;border:none;padding:8px 16px;border-radius:8px;'>View & Apply</button>
                            </a>
                        </div>
                    """, unsafe_allow_html=True)
    else:
        st.info("No jobs found.")

    # --- Admin Add Job ---
    if st.session_state.is_admin:
        st.markdown("### ➕ Add New Job")
        role = st.text_input("Role", key="admin_role")
        company = st.text_input("Company", key="admin_company")
        location = st.text_input("Location", key="admin_location")
        job_type = st.text_input("Type", key="admin_type")
        skills = st.text_input("Skills", key="admin_skills")
        apply_link = st.text_input("Apply Link", key="admin_link")

        if st.button("Add Job", key="admin_add_btn"):
            new_job = pd.DataFrame([{
                "Role": role,
                "Company": company,
                "Location": location,
                "Type": job_type,
                "Skills": skills,
                "Apply Link": apply_link
            }])
            jobs_df = pd.concat([jobs_df, new_job], ignore_index=True)
            jobs_df.to_csv(jobs_file, index=False)
            st.success("✅ Job added successfully!")
