# -------------------- app.py --------------------
import streamlit as st
import pandas as pd
import os  # ✅ Add this to fix NameError
from utils.auth import load_users, authenticate, save_user, initialize_session

# --- App Config ---
st.set_page_config(page_title="EduMentor AI - Login Portal", layout="centered")

# --- Load user data ---
user_df = load_users()

# --- Initialize session state ---
for key in ["username", "role", "name", "StudentID"]:
    if key not in st.session_state:
        st.session_state[key] = None

# --- Login/Register Portal ---
if not st.session_state.username:
    st.title("🔐 EduMentor AI - Login Portal")
    tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])

    # --- Login Tab ---
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_submit = st.form_submit_button("Login")

        if login_submit:
            user = authenticate(username, password, user_df)
            if user is not None:
                initialize_session(user)  # Sets all session_state fields cleanly
                st.success(f"✅ Welcome {user['name']} ({user['role'].capitalize()})")
                st.rerun()
            else:
                st.error("❌ Invalid username or password.")

    # --- Register Tab ---
    with tab2:
        with st.form("register_form"):
            new_name = st.text_input("Full Name")
            new_username = st.text_input("Choose a Username")
            new_email = st.text_input("Email")
            new_password = st.text_input("Choose a Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            new_role = st.selectbox("Select Role", ["student", "faculty", "admin"])

            student_id = ""
            if new_role == "student":
                student_id = st.text_input("College ID")
            register_submit = st.form_submit_button("Register")
            if register_submit:
                if new_password != confirm_password:
                    st.warning("❗ Passwords do not match.")
                elif new_username in user_df["username"].values:
                    st.error("❌ Username already exists.")
                elif new_role == "student" and not student_id:
                    st.warning("❗ Please enter a valid College ID.")
                else:
                    save_user(
                        new_name, new_username, new_password,
                        new_role, new_email, student_id
                    )
                    st.success("✅ Registered successfully! Please log in.")
                    st.rerun()

# --- Dashboard after successful login ---
else:
    role = st.session_state["role"]
    username = st.session_state["username"]
    name = st.session_state["name"]
    student_id = st.session_state.get("StudentID", "")

    st.sidebar.markdown(f"👤 **Logged in as:** `{username}` ({role.capitalize()})")
    if role == "student":
        st.sidebar.markdown(f"🎓 **College ID:** `{student_id}`")

    if st.sidebar.button("🔓 Logout"):
        st.session_state.clear()
        st.rerun()

    # Load respective dashboard
    DASHBOARD_FILES = {
        "faculty": "dashboards/1_faculty_dashboard.py",
        "student": "dashboards/2_student_dashboard.py",
        "admin":   "dashboards/3_admin_dashboard.py"
    }

    dashboard_file = DASHBOARD_FILES.get(role)
    if dashboard_file and os.path.exists(dashboard_file):
        with open(dashboard_file, encoding="utf-8") as f:
            code = f.read()
            exec(code, globals())
    else:
        st.error("🚫 Dashboard file not found or unsupported role.")
