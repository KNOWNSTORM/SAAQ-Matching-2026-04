"""
Generic SAAQ candidate scorer.
Usage:
    python run_candidate.py victor --user-role 2
    python run_candidate.py candidates/victor.json --user-role 23

Outputs (4 files per candidate):
    1. SCORE_<CANDIDATE>.csv                -- all 50 roles scored
    2. AI_ANALYSIS_<CANDIDATE>_ROLE_<X>.csv -- best curated role analysis
    3. USER_ANALYSIS_<CANDIDATE>_ROLE_<Y>.csv -- user-forced role analysis
    4. <CANDIDATE> - <ROLE_SUMMARY> (<DATETIME>).pdf -- PDF report
"""

import csv
import os
import re
import sys
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from candidate_store import load_candidate
import role_matching_engine as engine


def main():
    if len(sys.argv) < 2:
        print("Usage: python run_candidate.py <candidate_slug|candidate_json_path> [--user-role N]")
        sys.exit(1)

    candidate_ref = sys.argv[1]
    user_role_id = None
    if "--user-role" in sys.argv:
        idx = sys.argv.index("--user-role")
        user_role_id = int(sys.argv[idx + 1])

    base_dir = os.path.dirname(os.path.abspath(__file__))
    loaded = load_candidate(candidate_ref, base_dir)
    candidate = loaded["candidate"]
    fitcheck = loaded["fitcheck_evidence"]

    # Override the engine's global CANDIDATE so all scoring functions use it
    engine.CANDIDATE = candidate

    csv_in = os.path.join(os.path.dirname(base_dir), "Roles", "SAAQ_Roles_v2.csv")
    final_dir = os.path.join(base_dir, "Final")
    os.makedirs(final_dir, exist_ok=True)

    slug = re.sub(r"[^A-Z0-9]+", "_", candidate["name"].upper()).strip("_")

    # ── 1. Score all 50 roles ───────────────────────────────────────────────
    results = engine.analyze_all_roles(csv_in)
    scores_path = os.path.join(final_dir, f"SCORE_{slug}.csv")
    engine.save_csv(results, scores_path)
    print_summary(results, candidate["name"])

    # ── 2. AI analysis: best role that has curated evidence ────────────────
    #    Fall back to overall top-1 if no curated evidence exists at all.
    ai_pick = results[0]
    if fitcheck:
        for r in results:
            if r["role_id"] in fitcheck:
                ai_pick = r
                break
    ai_path = os.path.join(final_dir,
                           f"AI_ANALYSIS_{slug}_ROLE_{ai_pick['role_id']}.csv")
    generate_analysis_csv(candidate, ai_pick, fitcheck, ai_path)
    print(f"  Saved: {os.path.basename(ai_path)}")

    # ── 3. User-forced analysis ─────────────────────────────────────────────
    if user_role_id is not None:
        forced = next((r for r in results if r["role_id"] == user_role_id), None)
        if forced:
            user_path = os.path.join(
                final_dir,
                f"USER_ANALYSIS_{slug}_ROLE_{user_role_id}.csv")
            generate_analysis_csv(candidate, forced, fitcheck, user_path)
            print(f"  Saved: {os.path.basename(user_path)}")
            
            # ── 4. Generate PDF report for user-specified role ─────────────
            pdf_path = generate_pdf_report(candidate, forced, fitcheck, final_dir)
            print(f"  Saved: {os.path.basename(pdf_path)}")
        else:
            print(f"  WARNING: Role {user_role_id} not found in results")

    print(f"\nScores saved -> {scores_path}")


# ── Helpers ─────────────────────────────────────────────────────────────────

def print_summary(results, name):
    print("\n" + "=" * 90)
    print(f"  ROLE MATCHING  --  {name}")
    print("=" * 90)
    hdr = f"{'RK':>2}  {'ID':>3}  {'SCORE':>6}  {'SKILLS':>6}  {'EXP':>5}  {'SAP':<12}  ROLE"
    print(hdr)
    print("-" * 90)
    for rank, r in enumerate(results[:15], start=1):
        ot = " [OT]" if r.get("opentext_required") else ""
        print(
            f"{rank:>2}  {r['role_id']:>3}  {r['total_score']:>6.1f}"
            f"  {r['skills_score']:>6.1f}  {r['experience_score']:>5.1f}"
            f"  {str(r['sap_depth']):<12}  {r['role_name'][:50]}{ot}"
        )
    print()
    print("Weights: skills=45%  experience=30%  deliverables=15%  seniority=10%")
    print("Exp penalties : context=-22  functional=-30  technical=-50  core=-65  OT=-70")
    print("Skills mult   : context=0.80  functional=0.78  technical=0.65  core=0.45  (zero SAP)")


def _split_pipe(text):
    """Split pipe-separated CSV text into clean items."""
    items = [s.strip().rstrip(";") for s in text.split("|") if s.strip()]
    return [i for i in items
            if not i.lower().startswith("sans être exhaustive")
            and not i.lower().startswith("exigences relatives")]


def generate_analysis_csv(candidate, result, fitcheck_evidence, out_path):
    """Generate a CSV analysis comparing candidate vs role requirements.
    Columns: section, requirement, status, candidate_assessment
    Output uses UTF-8 BOM so Excel auto-detects encoding.
    """
    rid = result["role_id"]
    evidence = fitcheck_evidence.get(rid)
    tier = engine._tier(result["total_score"])

    rows = []

    # Metadata row
    rows.append({
        "section": "METADATA",
        "requirement": f"Candidate: {candidate['name']}",
        "status": f"Score: {result['total_score']}/100",
        "candidate_assessment": (
            f"Role #{rid}: {result['role_name']} ({result['niveau']}) | "
            f"SAP: {result['sap_depth']} | {tier}"
        ),
    })

    if evidence:
        # ── Use curated evidence ────────────────────────────────────────
        for item in evidence.get("activites", []):
            st, body = _assessment_status_and_body(item["assessment"])
            rows.append({
                "section": "Activités principales",
                "requirement": item["requirement"],
                "status": st,
                "candidate_assessment": body,
            })

        for item in evidence.get("biens_livrables", []):
            st, body = _assessment_status_and_body(item["assessment"])
            rows.append({
                "section": "Biens livrables",
                "requirement": item["requirement"],
                "status": st,
                "candidate_assessment": body,
            })

        for item in evidence.get("attentes", []):
            rows.append({
                "section": "Exigences minimales",
                "requirement": item["requirement"],
                "status": item["status"],
                "candidate_assessment": item["assessment"],
            })
    else:
        # ── Fallback: list role requirements from CSV, mark as uncurated ─
        for item in _split_pipe(result.get("activites_principales", "")):
            rows.append({
                "section": "Activités principales",
                "requirement": item,
                "status": "N/A",
                "candidate_assessment": "Evidence not curated for this role",
            })
        for item in _split_pipe(result.get("biens_livrables", "")):
            rows.append({
                "section": "Biens livrables",
                "requirement": item,
                "status": "N/A",
                "candidate_assessment": "Evidence not curated for this role",
            })
        for item in _split_pipe(result.get("exigences_minimales", "")):
            rows.append({
                "section": "Exigences minimales",
                "requirement": item,
                "status": "N/A",
                "candidate_assessment": "Evidence not curated for this role",
            })

    # Write CSV (UTF-8 BOM for Excel)
    fields = ["section", "requirement", "status", "candidate_assessment"]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _assessment_status_and_body(assessment):
    if assessment.startswith("⚠️"):
        return "⚠️", assessment[2:].strip()
    if assessment.startswith("⚠"):
        return "⚠️", assessment[1:].strip()
    if assessment.startswith("✅"):
        return "✅", assessment[1:].strip()
    if assessment.startswith("❌"):
        return "❌", assessment[1:].strip()
    return "N/A", assessment


def generate_pdf_report(candidate, result, fitcheck_evidence, output_dir):
    """Generate a professional executive-level PDF report.
    
    Filename format: <Candidate Name> - <Role Summary> (<DateTime>).pdf
    """
    rid = result["role_id"]
    evidence = fitcheck_evidence.get(rid)
    tier = engine._tier(result["total_score"])
    
    # Create filename
    role_summary = result['role_name'][:30].strip()
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    filename = f"{candidate['name']} - {role_summary} ({timestamp}).pdf"
    pdf_path = os.path.join(output_dir, filename)
    
    # Create PDF document
    doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                           rightMargin=0.6*inch, leftMargin=0.6*inch,
                           topMargin=0.6*inch, bottomMargin=0.6*inch)
    
    story = []
    styles = getSampleStyleSheet()
    
    # Professional color scheme
    primary_color = colors.HexColor('#003366')  # Dark blue
    secondary_color = colors.HexColor('#0066CC')  # Medium blue
    accent_color = colors.HexColor('#E8F4F8')  # Light blue
    success_color = colors.HexColor('#2E7D32')  # Green
    warning_color = colors.HexColor('#F57C00')  # Orange
    
    # Custom styles
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=22,
        textColor=primary_color,
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#666666'),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    section_style = ParagraphStyle(
        'Section',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=primary_color,
        spaceAfter=12,
        spaceBefore=16,
        fontName='Helvetica-Bold',
        borderWidth=0,
        borderColor=secondary_color,
        borderPadding=0,
        leftIndent=0
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.black
    )
    
    # ══════════════════════════════════════════════════════════════════════
    # PAGE SOMMAIRE EXÉCUTIF
    # ══════════════════════════════════════════════════════════════════════
    
    story.append(Paragraph("ÉVALUATION DE CANDIDATURE", title_style))
    story.append(Paragraph("Société de l'assurance automobile du Québec", subtitle_style))
    story.append(Spacer(1, 0.15*inch))
    
    # Profil candidat
    position_para = Paragraph(result['role_name'], ParagraphStyle('PositionText', parent=body_style, fontSize=9))
    
    overview_data = [
        ['PROFIL DU CANDIDAT', ''],
        ['Nom', candidate['name']],
        ['Expérience TI totale', f"{candidate['total_it_years']} ans"],
        ['Expérience récente', f"{candidate['recent_years']} ans"],
        ['', ''],
        ['RÔLE CIBLÉ', ''],
        ['ID du rôle', f"#{rid}"],
        ['Poste', position_para],
        ['Niveau', result['niveau']],
        ['Contexte SAP', result['sap_depth'].upper()],
    ]
    
    overview_table = Table(overview_data, colWidths=[2.2*inch, 4.8*inch])
    overview_table.setStyle(TableStyle([
        # Header rows
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('ALIGN', (0, 0), (-1, 0), 'LEFT'),
        ('LEFTPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        
        ('BACKGROUND', (0, 5), (-1, 5), primary_color),
        ('TEXTCOLOR', (0, 5), (-1, 5), colors.white),
        ('FONTNAME', (0, 5), (-1, 5), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 5), (-1, 5), 12),
        ('LEFTPADDING', (0, 5), (-1, 5), 12),
        ('TOPPADDING', (0, 5), (-1, 5), 10),
        ('BOTTOMPADDING', (0, 5), (-1, 5), 10),
        
        # Data rows
        ('BACKGROUND', (0, 1), (0, 4), accent_color),
        ('BACKGROUND', (0, 6), (0, -1), accent_color),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ALIGN', (0, 1), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 1), (1, -1), 'LEFT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        
        # Borders
        ('LINEABOVE', (0, 0), (-1, 0), 2, primary_color),
        ('LINEBELOW', (0, 0), (-1, 0), 1, colors.white),
        ('LINEABOVE', (0, 5), (-1, 5), 1, colors.white),
        ('LINEBELOW', (0, 5), (-1, 5), 1, colors.white),
        ('BOX', (0, 0), (-1, -1), 1.5, primary_color),
        
        # Hide empty row
        ('LINEABOVE', (0, 4), (-1, 4), 0, colors.white),
        ('LINEBELOW', (0, 4), (-1, 4), 0, colors.white),
    ]))
    story.append(overview_table)
    story.append(Spacer(1, 0.2*inch))
    
    # Évaluation globale
    score_color = success_color if result['total_score'] >= 80 else (warning_color if result['total_score'] >= 60 else colors.HexColor('#C62828'))
    
    assessment_data = [
        ['ÉVALUATION GLOBALE', '', ''],
        ['Score final', f"{result['total_score']:.1f}/100", tier.upper()],
    ]
    
    assessment_table = Table(assessment_data, colWidths=[2.2*inch, 2*inch, 2.8*inch])
    assessment_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), score_color),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 13),
        ('ALIGN', (0, 0), (-1, 0), 'LEFT'),
        ('SPAN', (0, 0), (-1, 0)),
        
        ('BACKGROUND', (0, 1), (0, 1), accent_color),
        ('FONTNAME', (0, 1), (0, 1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 1), (1, 1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 1), (2, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 16),
        ('ALIGN', (0, 1), (0, 1), 'RIGHT'),
        ('ALIGN', (1, 1), (1, 1), 'CENTER'),
        ('ALIGN', (2, 1), (2, 1), 'CENTER'),
        ('TEXTCOLOR', (1, 1), (1, 1), score_color),
        ('TEXTCOLOR', (2, 1), (2, 1), score_color),
        
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 1), (-1, 1), 14),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 14),
        
        ('BOX', (0, 0), (-1, -1), 1.5, score_color),
        ('LINEBELOW', (0, 0), (-1, 0), 1, colors.white),
    ]))
    story.append(assessment_table)
    story.append(Spacer(1, 0.2*inch))
    
    # Tableau des composantes
    score_data = [
        ['COMPOSANTES DU SCORE', 'Score', 'Poids', 'Score pondéré'],
        ['Compétences techniques', f"{result['skills_score']:.1f}", '45%', f"{result['skills_score'] * 0.45:.1f}"],
        ['Correspondance expérience', f"{result['experience_score']:.1f}", '30%', f"{result['experience_score'] * 0.30:.1f}"],
        ['Livrables prouvés', f"{result['deliverables_score']:.1f}", '15%', f"{result['deliverables_score'] * 0.15:.1f}"],
        ['Niveau de séniorité', f"{result['seniority_score']:.1f}", '10%', f"{result['seniority_score'] * 0.10:.1f}"],
        ['', '', '', ''],
        ['SCORE TOTAL', '', '', f"{result['total_score']:.1f}"],
    ]
    
    score_table = Table(score_data, colWidths=[2.8*inch, 1.4*inch, 1.2*inch, 1.6*inch])
    score_table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (-1, 0), 'CENTER'),
        
        # Data rows
        ('BACKGROUND', (0, 1), (0, 4), accent_color),
        ('FONTNAME', (0, 1), (0, 4), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, 4), 10),
        ('ALIGN', (0, 1), (0, 4), 'LEFT'),
        ('ALIGN', (1, 1), (-1, 4), 'CENTER'),
        
        # Total row
        ('BACKGROUND', (0, 6), (-1, 6), primary_color),
        ('TEXTCOLOR', (0, 6), (-1, 6), colors.white),
        ('FONTNAME', (0, 6), (-1, 6), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 6), (-1, 6), 12),
        ('ALIGN', (0, 6), (0, 6), 'LEFT'),
        ('ALIGN', (3, 6), (3, 6), 'CENTER'),
        
        # Padding
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        
        # Borders
        ('BOX', (0, 0), (-1, -1), 1.5, secondary_color),
        ('LINEBELOW', (0, 0), (-1, 0), 1, colors.white),
        ('LINEABOVE', (0, 6), (-1, 6), 1.5, colors.white),
        ('GRID', (0, 1), (-1, 4), 0.5, colors.HexColor('#CCCCCC')),
        
        # Hide empty row
        ('LINEABOVE', (0, 5), (-1, 5), 0, colors.white),
        ('LINEBELOW', (0, 5), (-1, 5), 0, colors.white),
    ]))
    story.append(score_table)
    
    # ══════════════════════════════════════════════════════════════════════
    # DETAILED ASSESSMENT (if evidence exists)
    # ══════════════════════════════════════════════════════════════════════
    
    if evidence:
        story.append(PageBreak())
        
        # Style for table cells (shared across all tables)
        cell_style = ParagraphStyle(
            'CellText',
            parent=body_style,
            fontSize=8,
            leading=10,
            wordWrap='CJK'
        )
        
        # Activities Assessment
        activites = evidence.get("activites", [])
        if activites:
            story.append(Paragraph("ACTIVITÉS PRINCIPALES", section_style))
            
            met_count = sum(1 for item in activites if _assessment_status_and_body(item["assessment"])[0] in ["MET", "EXCEEDS"])
            story.append(Paragraph(
                f"Couverture: {met_count}/{len(activites)} activités démontrées",
                body_style
            ))
            story.append(Spacer(1, 0.1*inch))
            
            # Tableau des activités
            act_data = [['#', 'Exigence', 'Statut', 'Preuve']]
            
            for idx, item in enumerate(activites, 1):
                status_raw, body = _assessment_status_and_body(item["assessment"])
                status_display = "MET" if status_raw in ["MET", "EXCEEDS", "✅"] else ("PARTIAL" if status_raw == "⚠️" else "GAP")
                
                # Use Paragraph for text wrapping
                req_para = Paragraph(item['requirement'], cell_style)
                evidence_para = Paragraph(body, cell_style)
                
                act_data.append([str(idx), req_para, status_display, evidence_para])
            
            act_table = Table(act_data, colWidths=[0.3*inch, 2.2*inch, 0.7*inch, 3.8*inch])
            act_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (2, 1), (2, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                
                ('BACKGROUND', (0, 1), (0, -1), accent_color),
                ('BACKGROUND', (2, 1), (2, -1), accent_color),
                
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(act_table)
            story.append(Spacer(1, 0.15*inch))
        
        # Deliverables Assessment
        livrables = evidence.get("biens_livrables", [])
        if livrables:
            story.append(Paragraph("BIENS LIVRABLES", section_style))
            
            met_count = sum(1 for item in livrables if _assessment_status_and_body(item["assessment"])[0] in ["MET", "EXCEEDS"])
            story.append(Paragraph(
                f"Couverture: {met_count}/{len(livrables)} prouvés",
                body_style
            ))
            story.append(Spacer(1, 0.1*inch))
            
            liv_data = [['#', 'Livrable', 'Statut', 'Preuve']]
            for idx, item in enumerate(livrables, 1):
                status_raw, body = _assessment_status_and_body(item["assessment"])
                status_display = "PROVEN" if status_raw in ["MET", "EXCEEDS", "✅"] else "PARTIAL"
                
                # Use Paragraph for text wrapping
                req_para = Paragraph(item['requirement'], cell_style)
                evidence_para = Paragraph(body, cell_style)
                
                liv_data.append([str(idx), req_para, status_display, evidence_para])
            
            liv_table = Table(liv_data, colWidths=[0.3*inch, 2*inch, 0.8*inch, 3.9*inch])
            liv_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (2, 1), (2, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                
                ('BACKGROUND', (0, 1), (0, -1), accent_color),
                ('BACKGROUND', (2, 1), (2, -1), accent_color),
                
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(liv_table)
            story.append(Spacer(1, 0.15*inch))
        
        # Minimum Requirements
        attentes = evidence.get("attentes", [])
        if attentes:
            story.append(Paragraph("EXIGENCES MINIMALES", section_style))
            
            met_count = sum(1 for item in attentes if "MET" in item['status'] or "✅" in item['status'])
            story.append(Paragraph(
                f"Exigences rencontrées: {met_count}/{len(attentes)}",
                body_style
            ))
            story.append(Spacer(1, 0.1*inch))
            
            att_data = [['#', 'Exigence', 'Statut', 'Évaluation']]
            for idx, item in enumerate(attentes, 1):
                status_display = "MET" if "✅" in item['status'] else ("PARTIAL" if "⚠" in item['status'] else "GAP")
                
                # Use Paragraph for text wrapping
                req_para = Paragraph(item['requirement'], cell_style)
                assess_para = Paragraph(item['assessment'], cell_style)
                
                att_data.append([str(idx), req_para, status_display, assess_para])
            
            att_table = Table(att_data, colWidths=[0.3*inch, 2.5*inch, 0.7*inch, 3.5*inch])
            att_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (2, 1), (2, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                
                ('BACKGROUND', (0, 1), (0, -1), accent_color),
                ('BACKGROUND', (2, 1), (2, -1), accent_color),
                
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(att_table)
    
    # Pied de page
    story.append(Spacer(1, 0.2*inch))
    footer_text = f"Généré: {datetime.now().strftime('%Y-%m-%d %H:%M')} | Système d'appariement de rôles SAAQ"
    story.append(Paragraph(footer_text, ParagraphStyle('Footer', parent=styles['Normal'], fontSize=7, textColor=colors.grey, alignment=TA_CENTER)))
    
    # Build PDF
    doc.build(story)
    return pdf_path


if __name__ == "__main__":
    main()
