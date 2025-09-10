import streamlit as st
import os
import base64
import pandas as pd
from datetime import datetime
from PyPDF2 import PdfReader

# --- Assignment file paths ---
ASSIGN_CSV = "data/assignments.csv"
ASSIGN_FILEDIR = "assignments/files"

# --- Page Setup ---
st.set_page_config(page_title="EduMentor AI - Student Dashboard", layout="wide")
st.title("🎓 Student Dashboard")

# --- Session Info ---
student_id = st.session_state.get("StudentID", st.session_state.get("username"))
student_name = st.session_state.get("name", "Student")
st.success(f"Welcome {student_name} (ID: {student_id})")

# --- Tab Layout ---
tabs = st.tabs([
    "📂 Download Academic Report",
    "🎯 Personalized Recommendations",
    "🎓 Course Materials & Career Roadmap",
    "📚 To-Do & Study Planner",
    "📥 Upload Assignments"
])

# ---------------- Tab 1: Download Academic Report ----------------
with tabs[0]:
    st.subheader("📂 Academic Report")
    report_path = f"reports/{student_id}_report.pdf"

    if os.path.exists(report_path):
        with open(report_path, "rb") as f:
            st.download_button("📥 Download Your Report (PDF)", f, file_name="Academic_Report.pdf")

        st.markdown("""
        ### 🧾 What does this report include?
        - ✅ Final Performance Prediction
        - ⚠️ Risk Level Assessment
        - 💡 Personalized Suggestions
        - 📘 Summary of Your Academic Metrics

        📌 **Make sure to download and review your report. This helps you and your faculty plan improvements.**
        """)
    else:
        st.info("📄 Your report will appear here once faculty uploads prediction.")

# ---------------- Tab 2: Personalized Recommendations ----------------
with tabs[1]:
    st.subheader("🎯 Study & Improvement Suggestions")
    if os.path.exists(report_path):
        try:
            reader = PdfReader(report_path)
            text = "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])

            if "Recommendation:" in text:
                lines = text.splitlines()
                summary = {}
                for line in lines:
                    if "Prediction :" in line:
                        summary["Prediction"] = line.split(":")[-1].strip()
                    elif "Risk Level :" in line:
                        summary["Risk Level"] = line.split(":")[-1].strip()
                    elif "Reason:" in line:
                        summary["Reason"] = line.split("Reason:")[-1].strip()
                    elif "Recommendation:" in line:
                        summary["Recommendation"] = line.split("Recommendation:")[-1].strip()

                st.markdown("### 📊 Performance Summary Table")
                st.table(summary.items())

                st.markdown("---")
                st.info(f"📌 Primary Recommendation: **{summary.get('Recommendation', 'N/A')}**")

                st.markdown("""
                ### ✨ Pro Tips to Act on Recommendation:
                - 🧠 **Understand your weak areas**: Refer to the `Reason` field above.
                - 📅 **Plan corrective action**: Update your study planner with focused goals.
                - 🧭 **Use Career Roadmaps and Courses tab** for focused learning.
                - 📈 **Follow-up with Faculty** for mentoring sessions.
                """)
            else:
                st.warning("⚠️ Could not find recommendation in your report.")
        except Exception as e:
            st.error(f"❌ Error reading report: {e}")
    else:
        st.warning("⚠️ Report not yet generated. Contact your faculty.")

# ---------------- Tab 3: Career Roadmap & Materials ----------------
# ---------------- Tab 3: Career Roadmap & Materials ----------------
with tabs[2]:
    st.subheader("🎓 Career & Learning Resources")
    career_tab, courses_tab = st.tabs(["🗺️ Career Role Roadmaps", "🎓 Courses & Resources"])

    with career_tab:
        st.markdown("### 🛤️ Choose a Role to Explore")

        roles_path = "data/roles_data.csv"
        roles_data = pd.read_csv(roles_path) if os.path.exists(roles_path) else pd.DataFrame()

        if not roles_data.empty:
            for _, row in roles_data.iterrows():
                with st.expander(f"{row['Emoji']} {row['Role']}"):
                    st.markdown(f""" 
                    **🛠️ Technologies Used:** `{row['Technologies']}`  
                    **📍 Domain Areas:** _{row['Domains']}_  
                    **💡 Real-World Projects to Try:**  
                    - {row['ProjectIdeas'].replace(',', '\n- ')}
                    """)
        else:
            st.warning(f"⚠️ Role roadmap data not found. Please ensure `{roles_path}` exists.")
with courses_tab:
    st.markdown("### 🎓 Curated Learning Platforms & Tooling Guides")
    courses = [
        {
            "emoji": "🦅",
            "title": "CS50 by Harvard",
            "desc": "Legendary entry-level computer-science MOOC covering C, Python & web basics.",
            "tech": "C • Python • Flask • SQL • HTML/CSS",
            "learn": "Gain a solid foundation in computer science and programming logic.",
            "url": "https://cs50.harvard.edu"
        },
        {
            "emoji": "🌐",
            "title": "FreeCodeCamp",
            "desc": "Self-paced, project-centric web-dev curriculum with certificates.",
            "tech": "HTML • CSS • JavaScript • React • D3",
            "learn": "Learn full-stack web development through hands-on projects.",
            "url": "https://www.freecodecamp.org"
        },
        {
            "emoji": "☁️",
            "title": "AWS Cloud Practitioner",
            "desc": "Foundational course for understanding core AWS services and cloud basics.",
            "tech": "AWS EC2 • S3 • Lambda • IAM • CloudWatch",
            "learn": "Master cloud computing concepts and AWS core services.",
            "url": "https://www.aws.training/Details/Curriculum?id=20685"
        },
        {
            "emoji": "🧠",
            "title": "DeepLearning.AI by Andrew Ng",
            "desc": "Comprehensive specialization on Deep Learning using TensorFlow.",
            "tech": "Python • TensorFlow • Neural Nets • CNNs • RNNs",
            "learn": "Understand modern deep learning architectures and deploy models.",
            "url": "https://www.deeplearning.ai/"
        },
        {
            "emoji": "🧰",
            "title": "Docker Essentials",
            "desc": "Get started with containerization and DevOps using Docker.",
            "tech": "Docker CLI • Dockerfile • Images • Containers • Volumes",
            "learn": "Package applications into portable containers.",
            "url": "https://www.docker.com/101-tutorial"
        },
        {
            "emoji": "🐍",
            "title": "Python for Everybody (UMich)",
            "desc": "A beginner-friendly course on Python programming basics.",
            "tech": "Python • Functions • Data Structures • Files • APIs",
            "learn": "Write clean Python code and interact with web data.",
            "url": "https://www.coursera.org/specializations/python"
        },
        {
            "emoji": "🚀",
            "title": "Node.js Crash Course",
            "desc": "Build fast and scalable backend apps with JavaScript.",
            "tech": "Node.js • Express.js • MongoDB • REST API",
            "learn": "Develop server-side apps with real-world use cases.",
            "url": "https://www.youtube.com/watch?v=fBNz5xF-Kx4"
        },
        {
            "emoji": "📦",
            "title": "Git & GitHub by Atlassian",
            "desc": "Official tutorials for version control and collaboration.",
            "tech": "Git CLI • GitHub • Branching • Pull Requests • Merging",
            "learn": "Track and manage changes in your codebase.",
            "url": "https://www.atlassian.com/git/tutorials"
        },
        {
            "emoji": "🧮",
            "title": "Kaggle Micro-Courses",
            "desc": "Short, interactive ML and data science courses.",
            "tech": "Pandas • NumPy • Scikit-learn • XGBoost",
            "learn": "Explore data science, machine learning and competitions.",
            "url": "https://www.kaggle.com/learn"
        },
        {
            "emoji": "📊",
            "title": "Power BI Guided Learning",
            "desc": "Official Power BI tutorials for business analytics.",
            "tech": "Power BI • DAX • Power Query • Dashboards",
            "learn": "Create powerful interactive reports and dashboards.",
            "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi"
        },
        {
            "emoji": "📦",
            "title": "PostgreSQL for Developers",
            "desc": "Modern SQL database training with advanced querying.",
            "tech": "PostgreSQL • SQL • Joins • Indexing • Triggers",
            "learn": "Design scalable databases and write complex queries.",
            "url": "https://www.udemy.com/course/the-complete-sql-bootcamp/"
        },
        {
            "emoji": "🛠️",
            "title": "VS Code Productivity Tips",
            "desc": "Master shortcuts, extensions and customizations in VS Code.",
            "tech": "VS Code • Git • Extensions • Themes • Debugging",
            "learn": "Speed up coding with tips and tools for Visual Studio Code.",
            "url": "https://www.youtube.com/watch?v=ifTF3ags0XI"
        }
    ]

    for course in courses:
        with st.container():
            st.markdown(f"""
            <div style="border: 1px solid #CCC; border-radius: 10px; padding: 15px; margin: 10px 0;">
                <h4>{course['emoji']} {course['title']}</h4>
                <p>{course['desc']}</p>
                <p><strong>Tech Stack:</strong> <code>{course['tech']}</code></p>
                <p><strong>What You'll Learn:</strong> {course['learn']}</p>
                <a href="{course['url']}" target="_blank">🌐 Visit Official Site</a>
            </div>
            """, unsafe_allow_html=True)

# ---------------- Tab 4: To-Do & Study Planner ----------------
with tabs[3]:
    st.subheader("📚 Study Planner")
    planner_csv = f"data/{student_id}_todo.csv"
    if os.path.exists(planner_csv):
        todo_df = pd.read_csv(planner_csv)
    else:
        todo_df = pd.DataFrame(columns=["Task", "Status"])

    with st.form("todo_form"):
        task = st.text_input("Task")
        status = st.selectbox("Status", ["Not Started", "In Progress", "Completed"])
        submit = st.form_submit_button("➕ Add Task")
        if submit and task:
            todo_df = pd.concat([todo_df, pd.DataFrame([{"Task": task, "Status": status}])], ignore_index=True)
            todo_df.to_csv(planner_csv, index=False)
            st.rerun()

    if not todo_df.empty:
        st.markdown("### 📝 Your Tasks")
        updated_df = st.data_editor(todo_df, num_rows="dynamic", use_container_width=True)
        updated_df.to_csv(planner_csv, index=False)

import base64  # ✅ Required for inline PDF preview

# ---------------- Tab 5: Upload Assignments ----------------
with tabs[4]:
    st.subheader("📥 Upload Assignments")
    uploaded = st.file_uploader("Upload assignment file (PDF/Image)", type=["pdf", "jpg", "png"], key="student_general_upload")
    if uploaded:
        upload_dir = os.path.join("uploads", student_id)
        os.makedirs(upload_dir, exist_ok=True)
        save_path = os.path.join(upload_dir, uploaded.name)
        with open(save_path, "wb") as f:
            f.write(uploaded.read())
        st.success(f"✅ Uploaded successfully to: `{save_path}`")

    st.markdown("---")
    st.subheader("📘 View Assignments Posted by Faculty")

    if os.path.exists(ASSIGN_CSV):
        df = pd.read_csv(ASSIGN_CSV)
        if not df.empty:
            df["DueDate"] = pd.to_datetime(df["DueDate"])
            today = pd.to_datetime(datetime.now().date())

            for _, row in df.iterrows():
                with st.expander(f"📘 {row['Title']} ({row['Subject']}) - Due: {row['DueDate'].date()}"):
                    st.markdown(f"**📄 Description:** {row['Description']}")
                    st.markdown(f"**📅 Due Date:** {row['DueDate'].date()}")

                    # --- Enhanced: Faculty attached file preview ---
                    attach_path = row.get("File URL") or row.get("AttachPath")
                    if isinstance(attach_path, str) and attach_path.strip() and os.path.exists(attach_path):
                        filename = os.path.basename(attach_path)
                        ext = filename.split(".")[-1].lower()

                        if ext in ("jpg", "jpeg", "png"):
                            st.image(attach_path, caption=filename, use_column_width=True)
                        elif ext == "pdf":
                            with open(attach_path, "rb") as pdf_file:
                                base64_pdf = base64.b64encode(pdf_file.read()).decode("utf-8")
                            pdf_viewer = f'<embed src="data:application/pdf;base64,{base64_pdf}" width="100%" height="500px" type="application/pdf">'
                            st.markdown(pdf_viewer, unsafe_allow_html=True)

                        with open(attach_path, "rb") as file:
                            st.download_button("📎 Download Attached File", file, file_name=filename)

                    # --- Student submission section ---
                    if today <= row["DueDate"]:
                        sub_key = f"upload_{row['ID']}_{student_id}"
                        sub_file = st.file_uploader(
                            f"📤 Upload your solution for: {row['Title']}",
                            type=["pdf", "jpg", "png"],
                            key=sub_key
                        )
                        if sub_file:
                            sub_dir = os.path.join("submissions", student_id)
                            os.makedirs(sub_dir, exist_ok=True)
                            sub_path = os.path.join(sub_dir, f"{row['Title'].replace(' ', '_')}_{sub_file.name}")
                            with open(sub_path, "wb") as f:
                                f.write(sub_file.read())
                            st.success(f"✅ Submitted successfully: `{sub_path}`")
                    else:
                        st.warning("⏳ Submission closed. Due date has passed.")
        else:
            st.info("📝 No assignments have been posted yet.")
    else:
        st.info("📝 Assignment data file not found.")
