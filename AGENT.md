# Agent Instructions for SAAQ Role Matching System

## Critical Lesson Learned

**ALWAYS FOLLOW THE DOCUMENTED PROCEDURE. DO NOT IMPROVISE.**

When a user asks to "analyze a candidate," they mean:
1. Use the existing Python scripts in `Analysis/`
2. Follow the documented workflow
3. Generate the standardized outputs (CSV/PDF/Markdown)

**DO NOT** provide manual analysis, summaries, or interpretations unless explicitly requested.

---

## The Correct Workflow

### When User Says: "Analyze candidate X"

**Step 1: Extract CV to Markdown (Quality Assurance)**
```bash
python Analysis/extract_cv_to_md.py Analysis/candidates/{CV_filename}.docx
```
**Purpose**: Creates clean Markdown to prevent information loss during JSON creation

**Step 2: Locate the Candidate File**
```bash
ls Analysis/candidates/
```

**Step 3: Create JSON Profile (if not exists)**
- Review the extracted Markdown (from Step 1)
- Use `Analysis/candidates/template.json` as the structure
- Score each competency 0-100 based on CV evidence
- Cross-reference JSON against Markdown to verify completeness
- Save as `Analysis/candidates/{candidate_slug}.json`

**Step 4: Run the Scoring Engine**
```bash
python Analysis/run_candidate.py {candidate_slug}
```

**Step 5: Generate Executive Report (NEW - 2026-04-17)**
```bash
python Analysis/generate_executive_report.py {candidate_slug} --top-role
```

**Step 6: Present Results**
- Show terminal output (top 15 roles)
- Reference the generated files (CSV/PDF/Markdown)
- DO NOT re-interpret the scores manually

---

## Common Mistakes to Avoid

### ❌ WRONG: Manual Analysis
```
"Based on the CV, Amani is a strong candidate for data roles because..."
```
**Why wrong**: Bypasses the scoring system, introduces bias, ignores the documented methodology.

### ✅ CORRECT: Programmatic Analysis
```
"Running role matching analysis..."
[execute: python Analysis/run_candidate.py amani]
[execute: python Analysis/generate_executive_report.py amani --top-role]
"Results: Top role is #11 with score 81.0/100"
```

---

## Key System Components

### 1. Candidate JSON Structure
```json
{
  "name": "Full Name",
  "total_it_years": 9,
  "recent_years": 5,
  "competencies": {
    "data_architecture": 80,
    "etl_concepts": 90,
    "sap_abap": 0,
    ...
  },
  "deliverables_proven": {
    "data_models": 85,
    ...
  },
  "fitcheck_evidence": {}
}
```

**Scoring Guidelines**:
- 0 = No evidence
- 40-60 = Some exposure/adjacent experience
- 70-80 = Strong hands-on experience
- 85-100 = Expert level with multiple projects

### 2. The Scoring Formula
```
Total Score = (Skills × 45%) + (Experience × 30%) + (Deliverables × 15%) + (Seniority × 10%)
```

**SAP Penalty System**:
- `none`: No penalty
- `context`: -22% experience penalty, 0.80× skills multiplier
- `functional`: -30% experience penalty, 0.78× skills multiplier
- `technical`: -50% experience penalty, 0.65× skills multiplier
- `core`: -65% experience penalty, 0.45× skills multiplier

### 3. Output Files
1. **SCORE_{CANDIDATE}.csv** - All 50 roles ranked
2. **AI_ANALYSIS_{CANDIDATE}_ROLE_{X}.csv** - Best curated role
3. **USER_ANALYSIS_{CANDIDATE}_ROLE_{Y}.csv** - User-specified role (optional)
4. **{CANDIDATE} - {ROLE_SUMMARY} ({DATETIME}).pdf** - Professional PDF report (2026-04-16)
5. **EXECUTIVE_REPORT_{CANDIDATE}_ROLE_{X}.md** - Executive positioning one-pager (2026-04-17)

---

## Decision Tree for Agent Actions

```
User Request: "Analyze candidate X"
    ↓
Extract CV to Markdown (Quality Assurance)
    python Analysis/extract_cv_to_md.py Analysis/candidates/{CV}.docx
    ↓
Does JSON exist in Analysis/candidates/?
    ↓ NO
    Create JSON from CV using template.json
    Cross-reference against Markdown to verify completeness
    ↓ YES
    Run: python Analysis/run_candidate.py {slug}
    ↓
Generate Executive Report
    python Analysis/generate_executive_report.py {slug} --top-role
    ↓
Present terminal output + file locations (CSV/PDF/Markdown)
    ↓
DONE - Wait for user feedback
```

---

## When to Deviate from Procedure

**ONLY deviate if user explicitly requests**:
- "Explain the scoring methodology" → Provide technical explanation
- "Why did role X score higher than Y?" → Analyze competency weights
- "Create a summary for stakeholders" → Generate executive summary
- "Compare two candidates" → Run both, then compare outputs

**Default assumption**: User wants the standard programmatic analysis.

---

## Red Flags (Task Drift Indicators)

🚩 You're writing long explanations before running the script
🚩 You're manually interpreting CV content instead of scoring competencies
🚩 You're creating custom analysis formats not in the system
🚩 You're asking clarifying questions when the procedure is clear
🚩 You're suggesting improvements to the system mid-task

**When you see these**: Stop, re-read this file, follow the procedure.

---

## Quick Reference Commands

```bash
# Extract CV to Markdown (Quality Assurance)
python Analysis/extract_cv_to_md.py Analysis/candidates/{CV_filename}.docx

# List candidates
ls Analysis/candidates/

# Run analysis
python Analysis/run_candidate.py {candidate_slug}

# Generate executive report
python Analysis/generate_executive_report.py {candidate_slug} --top-role

# Run with user-specified role
python Analysis/run_candidate.py {candidate_slug} --user-role 23

# Check outputs
ls Analysis/Final/
```

---

## The Golden Rule

**"When in doubt, run the script. The system is the source of truth, not your interpretation."**

The scoring engine embeds years of domain expertise, calibrated weights, and validated methodologies. Your job is to:
1. Prepare the input (JSON profile)
2. Execute the system
3. Present the output
4. Answer questions about the results

**NOT** to replace the system with ad-hoc analysis.

---

## Version History
- 2026-04-17: Added executive positioning report generator (Markdown one-pagers)
- 2026-04-16: Added DOCX to Markdown extraction + PDF report generation
- 2026-04-14: Initial version based on Amani Sbaa analysis session

---

## Report Enhancements

### PDF Reports (2026-04-16)
Enhanced `run_candidate.py` with `generate_pdf_report()`:
- Auto-generates with `--user-role` flag
- Professional design: Dark blue scheme, rich tables, MET/PROVEN/GAP indicators
- Library: reportlab | Format: Letter (8.5" × 11") | Margins: 0.6"
- Filename: `<Candidate> - <Role Summary> (<DateTime>).pdf`

### Executive Reports (2026-04-17)
Created `generate_executive_report.py` for staffing manager positioning:
- Markdown one-pagers with score breakdown, strengths/gaps, SAP risk assessment
- Ramp-up estimates, Go/No-Go recommendations, alternative roles
- No dependencies (Python stdlib only)
- Filename: `EXECUTIVE_REPORT_<CANDIDATE>_ROLE_<X>.md`

**Usage**:
```bash
python Analysis/run_candidate.py amani --user-role 23  # PDF
python Analysis/generate_executive_report.py amani --top-role  # Markdown
```