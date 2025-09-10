# ---------------- dashboards/1_faculty_dashboard.py ----------------
import streamlit as st
import pandas as pd
import joblib
import os
from datetime import datetime
from utils.report_generator import generate_report

ASSIGN_CSV = "data/assignments.csv"
ASSIGN_FILEDIR = "assignments/files"
os.makedirs(ASSIGN_FILEDIR, exist_ok=True)
# ── App Config ─────────────────────────────────────────
st.set_page_config(page_title="Faculty Dashboard - EduMentor AI", layout="wide")
st.title("🧑‍🏫 Faculty Dashboard - EduMentor AI")

# ── Paths & Model ───────────────────────────────────────
MODEL = joblib.load("model/performance_model.pkl")
MASTER_CSV = "data/predictions.csv"
os.makedirs("data", exist_ok=True)
os.makedirs("predictions", exist_ok=True)
os.makedirs("reports", exist_ok=True)

# Initialize master CSV with correct columns if it doesn't exist
if not os.path.exists(MASTER_CSV):
    pd.DataFrame(columns=[
        "StudentID", "Name", "StudyHoursPerDay", "AttendancePercentage", "ExtraCurricular",
        "Backlogs", "CGPA", "OverallInternalMarks", "FinalResult", "RiskLevel",
        "ResultReason", "Recommendation"
    ]).to_csv(MASTER_CSV, index=False)

# ── Prediction Helper ──────────────────────────────────
def predict_student(df: pd.DataFrame) -> pd.DataFrame:
    feats = ["StudyHoursPerDay", "AttendancePercentage", "ExtraCurricular",
             "Backlogs", "CGPA", "OverallInternalMarks"]
    df["FinalResult"] = MODEL.predict(df[feats])

    reasons, risks, recs = [], [], []
    for _, r in df.iterrows():
        if r.FinalResult == "Fail":
            reasons.append("; ".join(filter(None, [
                "low CGPA" if r.CGPA < 6 else "",
                "active backlogs" if r.Backlogs > 0 else "",
                "low attendance (<60%)" if r.AttendancePercentage < 60 else ""
            ])))
            risks.append("High")
            recs.append("Attend remedials, meet mentor, improve study habits.")
        else:
            if r.CGPA >= 7 and r.Backlogs == 0:
                reasons.append("Good CGPA & no backlogs")
                risks.append("Low")
                recs.append("Great job! Keep up the momentum.")
            else:
                reasons.append("CGPA/backlogs need attention")
                risks.append("Moderate")
                recs.append("Strengthen weak areas, maintain attendance.")

    df["RiskLevel"] = risks
    df["ResultReason"] = reasons
    df["Recommendation"] = recs
    return df

# ── Tabs Setup ──────────────────────────────────────────
tabs = st.tabs([
    "📁 Upload Student Data",
    "🧑‍💻 Manual Prediction",
    "✏️ Post/Manage Assignment",
    "📊 Syllabus Coverage Insights",
    "📈 Class Performance Analytics",
    "📂 Syllabus Coverage Tracker"
])

# ── Tab 1: Bulk Upload ─────────────────────────────────
with tabs[0]:
    st.header("📁 Upload Student Data (CSV)")
    up = st.file_uploader("Upload CSV", type="csv", key="student_upload_csv")
    if up:
        src = pd.read_csv(up)
        required_cols = {"StudentID", "Name", "StudyHoursPerDay", "AttendancePercentage",
                         "ExtraCurricular", "Backlogs", "CGPA", "OverallInternalMarks"}
        if not required_cols.issubset(src.columns):
            st.error("CSV missing columns: " + ", ".join(required_cols - set(src.columns)))
        else:
            out = predict_student(src.copy())
            st.dataframe(out)

            base = pd.read_csv(MASTER_CSV)
            if "StudentID" in base.columns:
                base = base[~base["StudentID"].isin(out["StudentID"])]
            pd.concat([base, out], ignore_index=True).to_csv(MASTER_CSV, index=False)

            for _, row in out.iterrows():
                row.to_frame().T.to_csv(f"predictions/{row.StudentID}_pred.csv", index=False)
                generate_report(row.StudentID, row.Name, row.FinalResult,
                                row.RiskLevel, row.ResultReason, row.Recommendation)

            st.success("✅ All predictions, PDFs, and CSVs saved.")
            st.download_button("📥 Download Batch CSV",
                               data=out.to_csv(index=False).encode(),
                               file_name="predicted_results.csv")

# ── Tab 2: Manual Prediction ───────────────────────────
with tabs[1]:
    st.header("🧑‍💻 Manual Prediction")
    with st.form("manual"):
        col1, col2 = st.columns(2)
        with col1:
            sid = st.text_input("Student ID")
            hrs = st.slider("Study Hours/Day", 0.0, 6.0, 2.0)
            att = st.slider("Attendance %", 40, 100, 75)
            bl  = st.slider("Backlogs", 0, 80, 0)
        with col2:
            name = st.text_input("Name")
            cgpa = st.slider("CGPA", 4.0, 10.0, 7.0)
            im   = st.slider("Internal Marks /40", 0, 40, 30)
            ex   = st.selectbox("Extra‑Curricular (0/1)", [0, 1])
        ok = st.form_submit_button("🔍 Predict")

    if ok:
        df = pd.DataFrame([{
            "StudentID": sid, "Name": name,
            "StudyHoursPerDay": hrs, "AttendancePercentage": att,
            "ExtraCurricular": ex, "Backlogs": bl,
            "CGPA": cgpa, "OverallInternalMarks": im
        }])
        out = predict_student(df)
        st.table(out)

        base = pd.read_csv(MASTER_CSV)
        if "StudentID" in base.columns:
            base = base[base["StudentID"] != sid]
        pd.concat([base, out], ignore_index=True).to_csv(MASTER_CSV, index=False)
        out.to_csv(f"predictions/{sid}_pred.csv", index=False)

        generate_report(sid, name, out.FinalResult.iloc[0],
                        out.RiskLevel.iloc[0], out.ResultReason.iloc[0],
                        out.Recommendation.iloc[0])
        st.success(f"✅ Saved CSV & PDF → reports/{sid}_report.pdf")
        
# 3️⃣  ASSIGNMENT MANAGEMENT  (NEW) ------------------------------------------
# 3️⃣  ASSIGNMENT MANAGEMENT ------------------------------------------
with tabs[2]:
    st.header("📑 Post / Manage Assignments")
    if os.path.exists(ASSIGN_CSV):
        assign_df = pd.read_csv(ASSIGN_CSV)
    else:
        assign_df = pd.DataFrame(columns=["ID", "Subject", "Title", "Description", "StartDate", "DueDate", "File URL"])

    subj_list = ["Mathematics I", "Mathematics II", "Physics", "Chemistry", "C Programming",
                 "Python Programming", "Data Structures", "DBMS", "Operating Systems",
                 "Machine Learning", "Software Engineering", "Web Technologies"]

    with st.expander("➕ Post New Assignment", expanded=False):
        with st.form("new_assign"):
            c1, c2 = st.columns(2)
            with c1:
                as_subj  = st.selectbox("Subject", subj_list)
                as_title = st.text_input("Title")
                as_start = st.date_input("Assigned Date", datetime.today())
                as_due   = st.date_input("Submission Deadline")
            with c2:
                as_det   = st.text_area("Instructions / Details", height=120)
                as_file  = st.file_uploader("Optional attachment (PDF/ZIP/Image)", type=["pdf", "zip", "jpg", "png"], key="assignment_upload_file")

            post_btn = st.form_submit_button("📤 Publish")
            if post_btn and as_title:
                new_id = int(assign_df["ID"].max() + 1) if not assign_df.empty else 1
                row = {
                    "ID": new_id, "Subject": as_subj, "Title": as_title,
                    "Description": as_det, "StartDate": as_start, "DueDate": as_due,
                    "File URL": ""
                }
                if as_file:
                    save_dir = f"{ASSIGN_FILEDIR}/{new_id}"
                    os.makedirs(save_dir, exist_ok=True)
                    file_path = os.path.join(save_dir, as_file.name)
                    with open(file_path, "wb") as f:
                        f.write(as_file.read())
                    row["File URL"] = file_path

                assign_df = pd.concat([assign_df, pd.DataFrame([row])], ignore_index=True)
                assign_df.to_csv(ASSIGN_CSV, index=False)
                st.success("✅ Assignment posted successfully!")
                st.rerun()

    if not assign_df.empty:
        st.markdown("### ✏️ Edit / Delete Existing Assignments")
        edited_df = st.data_editor(assign_df, num_rows="dynamic", use_container_width=True, key="edit_assignments")
        if st.button("💾 Save Assignment Edits"):
            edited_df.to_csv(ASSIGN_CSV, index=False)
            st.success("✅ Assignments updated.")

        del_ids = st.multiselect("🗑️ Select Assignment IDs to Delete", assign_df["ID"].tolist())
        if del_ids and st.button("⚠️ Delete Selected Assignments"):
            assign_df = assign_df[~assign_df["ID"].isin(del_ids)]
            assign_df.to_csv(ASSIGN_CSV, index=False)
            st.success(f"✅ Deleted Assignments with IDs: {', '.join(map(str, del_ids))}")
            st.rerun()
    st.markdown("---")
    st.header("📬 View Submitted Assignments")

    submissions_dir = "submissions"
    if not os.path.exists(submissions_dir):
        st.info("📂 No student submissions found yet.")
    else:
        for _, row in assign_df.iterrows():
            st.markdown(f"### 📘 {row['Title']} - {row['Subject']} (Due: {row['DueDate']})")

            assignment_id = row["ID"]
            assignment_submissions = []

            for student_folder in os.listdir(submissions_dir):
                student_path = os.path.join(submissions_dir, student_folder)
                if not os.path.isdir(student_path):
                    continue

                for file in os.listdir(student_path):
                    if str(assignment_id) in file or row['Title'].replace(' ', '_') in file:
                        file_path = os.path.join(student_path, file)
                        assignment_submissions.append((student_folder, file, file_path))

            if assignment_submissions:
                for student_id, filename, file_path in assignment_submissions:
                    st.markdown(f"👨‍🎓 **Student ID:** `{student_id}` &nbsp;&nbsp; 📄 **File:** `{filename}`")
                    with open(file_path, "rb") as f:
                        st.download_button("⬇️ Download", f, file_name=filename, key=f"download_{student_id}_{filename}")
            else:
                st.info("🚫 No submissions found for this assignment.")            
# ── Tab 3 : Syllabus Coverage Insights ────────────────
with tabs[3]:
    st.header("📊 Syllabus Coverage Insights")
    data_path   = "data"
    tracker_csv = os.path.join(data_path, "syllabus_tracker.csv")

    if os.path.exists(tracker_csv):
        df = pd.read_csv(tracker_csv)

        st.markdown("### 📚 Overall Coverage Summary")
        summary = df.groupby(["Subject", "CoverageStatus"]).size().unstack(fill_value=0)
        summary["Total"] = summary.sum(axis=1)
        summary["Completed %"] = (summary.get("Completed", 0) / summary["Total"] * 100).round(1)
        st.dataframe(summary.sort_values("Completed %", ascending=False))

        st.markdown("### 📊 Semester‑wise Completion")
        sem = df.groupby(["Semester", "CoverageStatus"]).size().unstack(fill_value=0)
        sem["Total"] = sem.sum(axis=1)
        sem["Completed %"] = (sem.get("Completed", 0) / sem["Total"] * 100).round(1)
        st.bar_chart(sem["Completed %"])
    else:
        st.warning("⚠️ No syllabus tracker data found. Please add data in the '📂 Syllabus Coverage Tracker' tab.")

# ── Tab 4 : Class Performance Analytics ───────────────
with tabs[4]:
    st.header("📈 Class Performance Analytics")
    analytics_file = st.file_uploader("Upload analytics CSV", type=["csv"], key="analytics")
    if analytics_file:
        perf_df = pd.read_csv(analytics_file)
        st.subheader("📊 Overall Stats")
        st.dataframe(perf_df.head())

        if "FinalResult" in perf_df.columns:
            st.bar_chart(perf_df["FinalResult"].value_counts())

        if "RiskLevel" in perf_df.columns:
            st.subheader("🌟 Risk Distribution")
            st.bar_chart(perf_df["RiskLevel"].value_counts())

        if "CGPA" in perf_df.columns:
            st.subheader("📚 CGPA Distribution")
            st.line_chart(perf_df["CGPA"])

# ── Tab 5 : Syllabus Coverage Tracker ─────────────────
with tabs[5]:
    st.header("📂 Syllabus Coverage Tracker")

    data_path   = "data"
    tracker_csv = os.path.join(data_path, "syllabus_tracker.csv")
    os.makedirs(data_path, exist_ok=True)

    if os.path.exists(tracker_csv):
        coverage_df = pd.read_csv(tracker_csv)
    else:
        coverage_df = pd.DataFrame(columns=["Subject", "Topic", "CoverageStatus",
                                            "Date", "FacultyName", "Semester"])

    subjects = [
        "Mathematics I", "Mathematics II", "Physics", "Chemistry", "Environmental Science",
        "Engineering Mechanics", "Basic Electrical Engineering", "Basic Electronics",
        "Engineering Graphics", "C Programming", "Python Programming", "Data Structures",
        "OOP with Java", "Operating Systems", "DBMS", "Computer Networks",
        "Software Engineering", "Web Technologies", "Machine Learning", "Artificial Intelligence",
        "Cloud Computing", "Cyber Security", "IoT", "Data Mining", "Digital Electronics",
        "Microprocessors", "Compiler Design", "Big Data", "Mobile Computing", "Signal Processing",
        "VLSI Design", "Embedded Systems", "Design & Analysis of Algorithms",
        "Computer Architecture", "Human Computer Interaction", "Blockchain", "DevOps",
        "Natural Language Processing", "Robotics"
    ]

    st.markdown("### ➕ Add New Entry")
    with st.form("add_coverage_form"):
        c1, c2 = st.columns(2)
        with c1:
            subject  = st.selectbox("Subject", subjects)
            topic    = st.text_input("Topic")
            status   = st.selectbox("Status", ["Not Started", "In Progress", "Completed"])
        with c2:
            date     = st.date_input("Date")
            faculty  = st.text_input("Faculty Name")
            semester = st.selectbox("Semester", [str(i) for i in range(1, 9)])

        add_it = st.form_submit_button("➕ Add Entry")
        if add_it:
            new_row = {
                "Subject": subject,
                "Topic": topic,
                "CoverageStatus": status,
                "Date": pd.to_datetime(date).strftime("%Y-%m-%d"),
                "FacultyName": faculty,
                "Semester": semester
            }
            coverage_df = pd.concat([coverage_df, pd.DataFrame([new_row])], ignore_index=True)
            coverage_df.to_csv(tracker_csv, index=False)
            st.success("✅ Entry added and saved!")
            st.rerun()

    st.markdown("### ✍️ Edit or Delete Entries")
    if not coverage_df.empty:
        cov_reset = coverage_df.reset_index()
        sel_rows  = st.multiselect("Select rows to delete", cov_reset["index"].tolist())

        edited = st.data_editor(
            cov_reset.drop(columns="index"),
            num_rows="dynamic",
            use_container_width=True,
            key="edit_table"
        )

        coverage_df = edited.drop(index=sel_rows).reset_index(drop=True) if sel_rows else edited
        coverage_df.to_csv(tracker_csv, index=False)

        st.download_button("📅 Download Tracker CSV",
                           data=coverage_df.to_csv(index=False).encode(),
                           file_name="syllabus_tracker.csv")

    else:
        st.info("ℹ️ No data yet. Add entries to begin tracking.")

    st.markdown("### 📊 Subject‑wise Completion %")
    if not coverage_df.empty:
        stats = coverage_df.groupby(["Subject", "CoverageStatus"]).size().unstack(fill_value=0)
        stats["Total"] = stats.sum(axis=1)
        stats["Completed %"] = (stats.get("Completed", 0) / stats["Total"] * 100).round(1)

        for subj, row in stats.iterrows():
            st.write(f"📘 {subj} — {int(row['Completed %'])}% Completed")
            st.progress(int(row["Completed %"]))
    else:
        st.info("ℹ️ Completion stats will appear once you add syllabus data.")
