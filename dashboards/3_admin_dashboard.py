# ---------------- dashboards/3_admin_dashboard.py ----------------
import streamlit as st
import pandas as pd
import os
import hashlib

# ── Page Setup ────────────────────────────────────────
st.set_page_config(page_title="Admin Dashboard – EduMentor AI", layout="wide")
st.title("🛡️ Admin Dashboard – EduMentor AI")

# ── File Paths ─────────────────────────────────────────
USER_CSV        = "data/users.csv"
PREDICT_CSV     = "data/predictions.csv"
ASSIGNMENT_CSV  = "data/faculty_assignments.csv"

# ── Load Data ──────────────────────────────────────────
def load_df(path, empty_cols):
    if os.path.exists(path):
        return pd.read_csv(path)
    else:
        return pd.DataFrame(columns=empty_cols)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

users_df   = load_df(USER_CSV, ["name", "username", "password", "role", "email", "StudentID"])
predict_df = load_df(PREDICT_CSV, [
    "StudentID", "Name", "StudyHoursPerDay", "AttendancePercentage",
    "ExtraCurricular", "Backlogs", "CGPA", "OverallInternalMarks",
    "FinalResult", "RiskLevel", "ResultReason", "Recommendation"
])
assign_df  = load_df(ASSIGNMENT_CSV, ["Title", "Subject", "Due Date", "Description", "File URL"])

# ── Dashboard Tabs ─────────────────────────────────────
tabs = st.tabs([
    "👥 Manage Users",
    "➕ Add New User",
    "📊 Student Performance Data",
    "📝 View Assignments",
    "📈 Analytics Overview",
    "📂 Export Reports"
])

# 1️⃣ Manage Users (View, Edit, Delete)
with tabs[0]:
    st.subheader("👥 Registered Users")

    col1, col2 = st.columns(2)
    with col1:
        role_filter = st.selectbox("🔍 Filter by Role", ["All", "student", "faculty", "admin"])
    with col2:
        keyword = st.text_input("🔎 Search by Username / Email")

    filtered_df = users_df.copy()
    if role_filter != "All":
        filtered_df = filtered_df[filtered_df["role"] == role_filter]
    if keyword:
        keyword = keyword.lower()
        filtered_df = filtered_df[
            filtered_df["username"].str.lower().str.contains(keyword) |
            filtered_df["email"].str.lower().str.contains(keyword)
        ]

    if filtered_df.empty:
        st.warning("No users found for your filter.")
    else:
        st.markdown("### ✏️ Edit Users (Click on any field to update)")
        edited_df = st.data_editor(filtered_df, num_rows="dynamic", use_container_width=True)

        if st.button("💾 Save Changes to User Data"):
            for idx, row in edited_df.iterrows():
                main_index = users_df[users_df["username"] == row["username"]].index
                if not main_index.empty:
                    users_df.loc[main_index[0]] = row
            users_df.to_csv(USER_CSV, index=False)
            st.success("✅ Changes saved to users.csv")

        st.markdown("### 🗑️ Delete Users")
        selected = st.multiselect("Select usernames to delete", filtered_df["username"].tolist())

        if selected and st.button("⚠️ Delete Selected Users"):
            users_df = users_df[~users_df["username"].isin(selected)]
            users_df.to_csv(USER_CSV, index=False)
            st.success(f"✅ Deleted users: {', '.join(selected)}")

# 2️⃣ Add New User
with tabs[1]:
    st.subheader("➕ Add New User")
    with st.form("add_user_form"):
        name = st.text_input("Full Name")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        email = st.text_input("Email")
        role = st.selectbox("Role", ["student", "faculty", "admin"])
        student_id = st.text_input("Student ID (if student)") if role == "student" else ""

        submit = st.form_submit_button("➕ Add User")

        if submit:
            if not (name and username and password and email and role):
                st.error("⚠️ All fields are required.")
            elif username in users_df["username"].values:
                st.error("⚠️ Username already exists.")
            else:
                hashed_pw = hash_password(password)
                new_user = pd.DataFrame([{
                    "name": name, "username": username, "password": hashed_pw,
                    "role": role, "email": email, "StudentID": student_id
                }])
                users_df = pd.concat([users_df, new_user], ignore_index=True)
                users_df.to_csv(USER_CSV, index=False)
                st.success(f"✅ Added new {role}: {username}")

# 3️⃣ Student Predictions
with tabs[2]:
    st.subheader("📊 All Student Predictions")
    if predict_df.empty:
        st.warning("No prediction data available yet.")
    else:
        st.dataframe(predict_df, use_container_width=True)
        with st.expander("📌 Risk Level Summary"):
            if "RiskLevel" in predict_df.columns:
                st.bar_chart(predict_df["RiskLevel"].value_counts())

# 4️⃣ View Assignments
with tabs[3]:
    st.subheader("📝 All Posted Assignments")
    if assign_df.empty:
        st.info("No assignments posted by faculty.")
    else:
        st.dataframe(assign_df, use_container_width=True)

# 5️⃣ Analytics Overview
with tabs[4]:
    st.subheader("📈 Platform Analytics")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Users", len(users_df))
        st.metric("Students", sum(users_df["role"] == "student"))
        st.metric("Faculty", sum(users_df["role"] == "faculty"))
    with col2:
        st.metric("Predicted Students", len(predict_df))
        st.metric("Assignments Posted", len(assign_df))

# 6️⃣ Export
with tabs[5]:
    st.subheader("📂 Export Full Data")
    if not users_df.empty:
        st.download_button("📥 Download Users CSV", users_df.to_csv(index=False), file_name="all_users.csv")
    if not predict_df.empty:
        st.download_button("📥 Download Predictions CSV", predict_df.to_csv(index=False), file_name="all_predictions.csv")
    if not assign_df.empty:
        st.download_button("📥 Download Assignments CSV", assign_df.to_csv(index=False), file_name="all_assignments.csv")
