"""
Generates a realistic fake patient discharge summary PDF for testing.
Run: python generate_sample_report.py
Output: sample_medical_report.pdf
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT

doc = SimpleDocTemplate(
    "sample_medical_report.pdf",
    pagesize=A4,
    rightMargin=2*cm, leftMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm
)

styles = getSampleStyleSheet()

# Custom styles
title_style = ParagraphStyle("title", fontSize=16, fontName="Helvetica-Bold",
                              alignment=TA_CENTER, spaceAfter=6)
subtitle_style = ParagraphStyle("subtitle", fontSize=11, fontName="Helvetica",
                                 alignment=TA_CENTER, spaceAfter=12, textColor=colors.grey)
heading_style = ParagraphStyle("heading", fontSize=12, fontName="Helvetica-Bold",
                                spaceBefore=14, spaceAfter=4, textColor=colors.HexColor("#1a3c5e"))
body_style = ParagraphStyle("body", fontSize=10, fontName="Helvetica",
                             spaceAfter=6, leading=14)
label_style = ParagraphStyle("label", fontSize=10, fontName="Helvetica-Bold", spaceAfter=2)

story = []

# ── Header ──────────────────────────────────────────────────────────
story.append(Paragraph("City General Hospital", title_style))
story.append(Paragraph("Department of Cardiology & Internal Medicine", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1a3c5e")))
story.append(Spacer(1, 0.4*cm))
story.append(Paragraph("PATIENT DISCHARGE SUMMARY", ParagraphStyle("h", fontSize=13,
             fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=10)))

# ── Patient info table ───────────────────────────────────────────────
patient_data = [
    ["Patient Name:", "John Michael Carter", "MRN:", "CGH-2026-048321"],
    ["Date of Birth:", "14 March 1968 (Age 58)", "Gender:", "Male"],
    ["Admission Date:", "22 May 2026", "Discharge Date:", "29 May 2026"],
    ["Ward:", "Cardiology Ward 4B", "Consultant:", "Dr. Sarah Al-Rashidi, MD"],
    ["GP:", "Dr. Farouk Osman", "Insurance:", "BlueCross Shield #BC-7741"],
]
t = Table(patient_data, colWidths=[3.5*cm, 6*cm, 2.8*cm, 5.2*cm])
t.setStyle(TableStyle([
    ("FONTNAME", (0,0), (-1,-1), "Helvetica"),
    ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
    ("FONTNAME", (2,0), (2,-1), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#f0f4f8")),
    ("ROWBACKGROUNDS", (0,0), (-1,-1), [colors.HexColor("#f0f4f8"), colors.white]),
    ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c0cdd8")),
    ("PADDING", (0,0), (-1,-1), 5),
]))
story.append(t)
story.append(Spacer(1, 0.5*cm))

# ── Admitting diagnosis ──────────────────────────────────────────────
story.append(Paragraph("1. Admitting Diagnosis", heading_style))
story.append(Paragraph(
    "Acute Non-ST-Elevation Myocardial Infarction (NSTEMI) with secondary hypertensive urgency. "
    "Patient presented via emergency department with a 3-hour history of central crushing chest pain "
    "radiating to the left arm, associated with diaphoresis and mild shortness of breath. "
    "Initial ECG demonstrated ST depression in leads V4–V6 and elevated troponin I (4.8 ng/mL, "
    "reference range &lt;0.04 ng/mL).", body_style))

# ── Clinical history ─────────────────────────────────────────────────
story.append(Paragraph("2. Relevant Medical History", heading_style))
story.append(Paragraph(
    "<b>Past Medical History:</b> Type 2 Diabetes Mellitus (diagnosed 2014), Essential Hypertension "
    "(diagnosed 2011), Hyperlipidaemia, Obesity (BMI 31.4 kg/m²), former smoker (quit 2019, "
    "30 pack-year history).", body_style))
story.append(Paragraph(
    "<b>Family History:</b> Father deceased at age 62 from acute MI. Mother alive with controlled "
    "hypertension and Type 2 Diabetes.", body_style))
story.append(Paragraph(
    "<b>Allergies:</b> Penicillin (anaphylaxis). No known drug-drug interactions identified.", body_style))

# ── Investigations ───────────────────────────────────────────────────
story.append(Paragraph("3. Investigations & Results", heading_style))

story.append(Paragraph("<b>3.1 Cardiac Biomarkers</b>", label_style))
bio_data = [
    ["Test", "Admission", "24h", "48h", "Reference Range", "Status"],
    ["Troponin I (ng/mL)", "4.8", "12.3", "6.1", "< 0.04", "HIGH ↑"],
    ["CK-MB (U/L)", "68", "142", "89", "< 25", "HIGH ↑"],
    ["BNP (pg/mL)", "310", "280", "195", "< 100", "HIGH ↑"],
    ["D-Dimer (mg/L)", "0.6", "0.5", "0.4", "< 0.5", "Borderline"],
]
bt = Table(bio_data, colWidths=[3.8*cm, 2*cm, 2*cm, 2*cm, 3.2*cm, 2.5*cm])
bt.setStyle(TableStyle([
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 8.5),
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3c5e")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f5f8fc")]),
    ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c0cdd8")),
    ("PADDING", (0,0), (-1,-1), 5),
    ("TEXTCOLOR", (5,1), (5,3), colors.red),
]))
story.append(bt)
story.append(Spacer(1, 0.3*cm))

story.append(Paragraph("<b>3.2 Blood Panel (Admission)</b>", label_style))
blood_data = [
    ["Test", "Result", "Reference Range", "Flag"],
    ["HbA1c", "8.2%", "< 5.7% (normal), < 7.0% (diabetic target)", "HIGH ↑"],
    ["Fasting Glucose", "11.4 mmol/L", "3.9 – 5.5 mmol/L", "HIGH ↑"],
    ["Total Cholesterol", "6.8 mmol/L", "< 5.0 mmol/L", "HIGH ↑"],
    ["LDL Cholesterol", "4.2 mmol/L", "< 2.6 mmol/L (diabetic)", "HIGH ↑"],
    ["HDL Cholesterol", "0.9 mmol/L", "> 1.0 mmol/L (male)", "LOW ↓"],
    ["eGFR (mL/min/1.73m²)", "62", "> 60 (Stage G2)", "Borderline"],
    ["Serum Creatinine", "108 μmol/L", "62–106 μmol/L", "Borderline"],
    ["Potassium", "4.1 mmol/L", "3.5 – 5.0 mmol/L", "Normal"],
    ["Sodium", "138 mmol/L", "135 – 145 mmol/L", "Normal"],
]
blt = Table(blood_data, colWidths=[4.5*cm, 2.5*cm, 6*cm, 2.5*cm])
blt.setStyle(TableStyle([
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 8.5),
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3c5e")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f5f8fc")]),
    ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c0cdd8")),
    ("PADDING", (0,0), (-1,-1), 5),
]))
story.append(blt)
story.append(Spacer(1, 0.3*cm))

story.append(Paragraph("<b>3.3 ECG Findings</b>", label_style))
story.append(Paragraph(
    "12-lead ECG on admission showed sinus rhythm at 88 bpm, ST depression of 1.5–2mm in leads "
    "V4–V6, T-wave inversion in leads I and aVL, no Q waves. Repeat ECG at 24 hours showed "
    "resolution of ST changes with persistent T-wave inversion in V5–V6. No evidence of complete "
    "heart block or malignant arrhythmia during admission.", body_style))

story.append(Paragraph("<b>3.4 Echocardiogram</b>", label_style))
story.append(Paragraph(
    "Transthoracic echocardiogram performed on Day 2. Left ventricular ejection fraction (LVEF) "
    "estimated at 48% (mildly reduced, reference &gt;55%). Mild hypokinesia of the lateral wall. "
    "No significant valvular disease. No pericardial effusion. Left ventricular hypertrophy "
    "consistent with longstanding hypertension.", body_style))

# ── Treatment ────────────────────────────────────────────────────────
story.append(Paragraph("4. Treatment During Admission", heading_style))
story.append(Paragraph(
    "Patient was managed with dual antiplatelet therapy (Aspirin 300mg loading then 75mg daily; "
    "Ticagrelor 180mg loading then 90mg twice daily), anticoagulation with Fondaparinux 2.5mg "
    "subcutaneous daily, high-intensity statin (Atorvastatin 80mg nocte), beta-blocker "
    "(Bisoprolol 2.5mg daily titrated to 5mg), ACE inhibitor (Ramipril 2.5mg daily), and "
    "sliding-scale insulin for glycaemic control.", body_style))
story.append(Paragraph(
    "Coronary angiography performed on Day 3 via right radial access revealed 70% stenosis of "
    "the mid left anterior descending artery (LAD) and 50% stenosis of the right coronary artery "
    "(RCA). Percutaneous coronary intervention (PCI) with drug-eluting stent placement to the "
    "LAD was performed successfully. TIMI 3 flow achieved post-procedure. No complications.", body_style))

# ── Discharge medications ────────────────────────────────────────────
story.append(Paragraph("5. Discharge Medications", heading_style))
meds = [
    ["Medication", "Dose", "Frequency", "Duration", "Purpose"],
    ["Aspirin", "75 mg", "Once daily (morning)", "Lifelong", "Antiplatelet"],
    ["Ticagrelor", "90 mg", "Twice daily", "12 months", "Antiplatelet (post-PCI)"],
    ["Atorvastatin", "80 mg", "Once daily (night)", "Lifelong", "Cholesterol / plaque stability"],
    ["Bisoprolol", "5 mg", "Once daily (morning)", "Lifelong", "Heart rate / cardiac remodelling"],
    ["Ramipril", "5 mg", "Once daily (morning)", "Lifelong", "Blood pressure / cardiac protection"],
    ["Metformin", "500 mg", "Twice daily (with meals)", "Ongoing", "Type 2 Diabetes"],
    ["Lansoprazole", "30 mg", "Once daily (morning)", "While on dual antiplatelet", "Gastric protection"],
    ["GTN spray", "400 mcg", "As needed (chest pain)", "PRN", "Angina relief"],
]
mt = Table(meds, colWidths=[3.2*cm, 1.8*cm, 3.5*cm, 3.2*cm, 3.8*cm])
mt.setStyle(TableStyle([
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 8.5),
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3c5e")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f5f8fc")]),
    ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c0cdd8")),
    ("PADDING", (0,0), (-1,-1), 5),
]))
story.append(mt)
story.append(Spacer(1, 0.3*cm))
story.append(Paragraph(
    "<b>Important:</b> Do NOT stop Aspirin or Ticagrelor without consulting your cardiologist. "
    "Stopping these medications increases the risk of stent thrombosis, which can be life-threatening.",
    ParagraphStyle("warn", fontSize=9, fontName="Helvetica", textColor=colors.red,
                   borderColor=colors.red, borderWidth=0.5, borderPadding=5,
                   borderRadius=3, spaceAfter=8)))

# ── Follow-up ────────────────────────────────────────────────────────
story.append(Paragraph("6. Follow-up Plan", heading_style))
followup = [
    ["Appointment", "Timeframe", "Location"],
    ["Cardiology clinic (post-PCI review)", "2 weeks", "CGH Cardiology OPD"],
    ["Cardiac rehabilitation programme", "Start within 4 weeks", "CGH Rehab Centre"],
    ["Repeat echocardiogram (LVEF reassessment)", "3 months", "CGH Cardiology"],
    ["Diabetic review + HbA1c recheck", "6 weeks", "GP or Diabetes Clinic"],
    ["Lipid panel recheck", "6 weeks", "GP"],
    ["Renal function (eGFR + creatinine)", "4 weeks", "GP"],
]
ft = Table(followup, colWidths=[7*cm, 4*cm, 4.5*cm])
ft.setStyle(TableStyle([
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3c5e")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f5f8fc")]),
    ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c0cdd8")),
    ("PADDING", (0,0), (-1,-1), 5),
]))
story.append(ft)

# ── Lifestyle advice ─────────────────────────────────────────────────
story.append(Paragraph("7. Lifestyle & Dietary Recommendations", heading_style))
story.append(Paragraph(
    "<b>Diet:</b> Follow a Mediterranean-style diet. Reduce saturated fats, processed foods, "
    "red meat, and high-sodium foods. Increase oily fish (2x/week), vegetables, whole grains, "
    "and legumes. Limit carbohydrates to manage blood glucose. Target daily sodium intake "
    "below 2g. Avoid grapefruit juice (interacts with Atorvastatin).", body_style))
story.append(Paragraph(
    "<b>Physical Activity:</b> Avoid strenuous activity for 2 weeks post-discharge. Begin "
    "light walking (15–20 minutes daily) after 1 week if symptom-free. Enrol in supervised "
    "cardiac rehabilitation before resuming moderate exercise. No heavy lifting for 4 weeks "
    "due to radial access site.", body_style))
story.append(Paragraph(
    "<b>Smoking:</b> Patient is an ex-smoker (quit 2019). Strongly advised to maintain "
    "abstinence. Smoking cessation support available via GP.", body_style))
story.append(Paragraph(
    "<b>Alcohol:</b> Limit to no more than 14 units per week. Avoid binge drinking.", body_style))
story.append(Paragraph(
    "<b>Driving:</b> Patient must not drive for 4 weeks post-NSTEMI/PCI as per DVLA guidelines. "
    "Must notify DVLA and inform insurance provider.", body_style))

# ── Danger signs ─────────────────────────────────────────────────────
story.append(Paragraph("8. When to Seek Emergency Help", heading_style))
story.append(Paragraph(
    "Call 999 / go to A&E immediately if you experience: chest pain lasting more than 15 minutes "
    "or not relieved by GTN spray; sudden severe shortness of breath; palpitations with dizziness "
    "or blackout; sudden weakness or numbness in arm or face (possible stroke); severe headache "
    "with visual disturbance.", body_style))

# ── Signature ────────────────────────────────────────────────────────
story.append(Spacer(1, 0.5*cm))
story.append(HRFlowable(width="100%", thickness=0.8, color=colors.grey))
story.append(Spacer(1, 0.3*cm))
sig_data = [
    ["Discharging Physician:", "Dr. Sarah Al-Rashidi, MD FRCP", "Date:", "29 May 2026"],
    ["Specialty:", "Consultant Cardiologist", "Signature:", "________________"],
]
st2 = Table(sig_data, colWidths=[3.5*cm, 6.5*cm, 2*cm, 3.5*cm])
st2.setStyle(TableStyle([
    ("FONTNAME", (0,0), (-1,-1), "Helvetica"),
    ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
    ("FONTNAME", (2,0), (2,-1), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("PADDING", (0,0), (-1,-1), 4),
]))
story.append(st2)

doc.build(story)
print("✅ sample_medical_report.pdf generated successfully!")
