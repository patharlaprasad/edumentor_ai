def generate_report(student_id, name, prediction, risk_level, reason, recommendation):
    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 10, "Student Performance Prediction Report", ln=True)
    pdf.ln(5)

    # Student details
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Student ID : {student_id}", ln=True)
    pdf.cell(0, 8, f"Name      : {name}", ln=True)
    pdf.ln(3)

    # Prediction & Risk Level
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, f"Prediction : {prediction}", ln=True)
    pdf.cell(0, 8, f"Risk Level : {risk_level}", ln=True)
    pdf.ln(4)

    # Reason & Recommendation multi-line text
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(0, 8, f"Reason:\n{reason}")
    pdf.ln(2)
    pdf.multi_cell(0, 8, f"Recommendation:\n{recommendation}")
    pdf.ln(5)

    # Save PDF to reports directory
    os.makedirs("reports", exist_ok=True)
    report_path = os.path.join("reports", f"{student_id}_report.pdf")
    pdf.output(report_path)
    return report_path
