# SAAQ Role Matching - Analysis Module

**Automated candidate scoring system for SAAQ RFP compliance verification.**

---

## Process Hook: When & Why This Runs

### Trigger Point
This analysis runs **when a candidate CV is submitted for SAAQ role consideration**.

### Purpose
1. **RFP Compliance**: Verify candidates meet SAAQ's 50 role profiles (competencies, experience thresholds, SAP depth)
2. **Objective Scoring**: Eliminate manual bias through standardized 0-100 scoring formula
3. **Evidence Trail**: Generate audit-ready CSV/PDF reports for procurement defense

### Integration Points
- **Input**: Candidate CV (DOCX) → Extracted to Markdown → Scored JSON profile
- **Processing**: Python scoring engine applies weighted formula + SAP/OpenText penalties
- **Output**: Ranked CSV (all 50 roles) + Detailed PDF report (top role)
- **Handoff**: Results feed into hiring decision workflow

### Why Automated?
- **Consistency**: Same scoring logic for all candidates (no evaluator variance)
- **Speed**: 50-role analysis in <5 seconds vs hours of manual review
- **Traceability**: Every score backed by competency evidence + formula transparency

---

## Quick Start

```bash
# 1. Extract CV to Markdown (quality assurance)
python Analysis/extract_cv_to_md.py Analysis/candidates/CV_Name.docx

# 2. Create JSON profile (if not exists)
cd candidates
cp template.json candidate_name.json
# Edit with competency scores

# 3. Run analysis
cd ..
python run_candidate.py candidate_name

# 4. Generate detailed report for specific role
python run_candidate.py candidate_name --user-role 23

# 5. Generate executive positioning report (NEW - 2026-04-17)
python generate_executive_report.py candidate_name --top-role
```

---

## Standard Workflow

### Step 1: Extract CV to Markdown
```bash
python Analysis/extract_cv_to_md.py Analysis/candidates/{CV_filename}.docx
```
**Purpose**: Creates clean Markdown to prevent information loss during JSON creation.

### Step 2: Create JSON Profile
- Review extracted Markdown
- Use `candidates/template.json` as structure
- Score each competency 0-100 based on CV evidence
- Cross-reference JSON against Markdown to verify completeness
- Save as `candidates/{candidate_slug}.json`

**Scoring Guidelines**:
- 0 = No evidence
- 40-60 = Some exposure/adjacent experience
- 70-80 = Strong hands-on experience
- 85-100 = Expert level with multiple projects

### Step 3: Run Scoring Engine
```bash
python run_candidate.py {candidate_slug}
```

**Output**: Terminal shows top 15 roles + generates `Final/SCORE_{CANDIDATE}.csv`

### Step 4: Review Top Roles
Check `Final/SCORE_*.csv` for best matches (score ≥ 70).

### Step 5: Curate Evidence (Optional - Required for Detailed Status)
**IMPORTANT**: This step is OPTIONAL but REQUIRED if you want ✅/⚠️/❌ status indicators in AI_ANALYSIS CSV files.

**Without this step:**
- Scores remain valid (calculated from competencies)
- AI_ANALYSIS shows "N/A" status (expected behavior)
- System works for filtering/ranking candidates

**With this step:**
- AI_ANALYSIS shows ✅/⚠️/❌ for each requirement
- Detailed CV evidence mapped to requirements
- Audit-ready compliance documentation

**Time Investment**: ~2-4 hours per role to manually map CV evidence to requirements.

For top 2-3 roles, add detailed evidence to JSON:
```json
{
  "fitcheck_evidence": {
    "23": {
      "activites": [
        {
          "requirement": "Agir à titre de responsable de l'installation...",
          "assessment": "✅ Alberta Health project: 24 months managing SQL Server environments"
        }
      ],
      "biens_livrables": [
        {
          "requirement": "Modèles physiques de données",
          "assessment": "⚠️ Data modeling experience evident but not SQL Server specific"
        }
      ],
      "attentes": [
        {
          "requirement": "Posséder un minimum de quatre (4) années...",
          "status": "✅ MET",
          "assessment": "9 years total IT experience, 5 years recent"
        }
      ]
    }
  }
}
```

### Step 6: Generate Detailed Reports
```bash
python run_candidate.py {candidate_slug} --user-role 23
```

**Output**:
- `AI_ANALYSIS_{CANDIDATE}_ROLE_{X}.csv` - Best curated role
- `USER_ANALYSIS_{CANDIDATE}_ROLE_{Y}.csv` - Specified role
- `{Candidate} - {Role Summary} ({DateTime}).pdf` - Professional PDF report

### Step 7: Generate Executive Positioning Report (NEW - 2026-04-17)
```bash
python generate_executive_report.py {candidate_slug} --top-role
```

**Output**: `EXECUTIVE_REPORT_{CANDIDATE}_ROLE_{X}.md` - Markdown one-pager with:
- Executive summary (score breakdown, strengths/gaps)
- SAP risk assessment (depth analysis, mitigation strategies)
- Ramp-up estimates (onboarding timeline)
- Go/No-Go recommendation (conditions, alternative roles)

---

## Output Files

### 1. SCORE_{CANDIDATE}.csv
All 50 roles ranked by total score (0-100).

**Columns**: role_id, role_name, niveau, total_score, skills_score, experience_score, deliverables_score, seniority_score, sap_depth, opentext_required, min_years

### 2. AI_ANALYSIS_{CANDIDATE}_ROLE_{X}.csv
Detailed assessment for best-fit role with curated evidence.

**Sections**: METADATA, Activités principales, Biens livrables, Exigences minimales

### 3. USER_ANALYSIS_{CANDIDATE}_ROLE_{Y}.csv
Same format as AI analysis, for user-specified role.

### 4. {CANDIDATE} - {ROLE_SUMMARY} ({DATETIME}).pdf
Professional PDF report with executive summary and detailed evidence tables.

### 5. EXECUTIVE_REPORT_{CANDIDATE}_ROLE_{X}.md (NEW - 2026-04-17)
Markdown one-pager for staffing managers with realistic positioning analysis:
- **Executive Summary**: Score breakdown, key strengths, critical gaps
- **Fit Analysis**: Competency alignment, deliverable proof, experience match
- **SAP Risk Assessment**: Depth classification, skills multiplier impact, mitigation strategies
- **Ramp-Up Estimate**: Onboarding timeline, training needs, productivity curve
- **Recommendation**: Go/No-Go decision with conditions and alternative roles

---

## Scoring Model

```
Total Score = (Skills × 45%) + (Experience × 30%) + (Deliverables × 15%) + (Seniority × 10%)
```

**SAP Penalty System**:
- `none`: No penalty
- `context`: -22 exp, 0.80× skills (SAP backdrop)
- `functional`: -30 exp, 0.78× skills (SAP process/config)
- `technical`: -50 exp, 0.65× skills (BW/DS/HANA tooling)
- `core`: -65 exp, 0.45× skills (ABAP/BASIS/HANA DBA)

**OpenText Penalty**: -70 experience (hard gap)

---

## Common Commands

```bash
# List candidates
ls candidates/

# Run analysis
python run_candidate.py candidate_name

# Run with specific role
python run_candidate.py candidate_name --user-role 23

# Check outputs
ls Final/
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| AI_ANALYSIS shows "N/A" status | **Expected behavior** - detailed evidence requires manual curation in `fitcheck_evidence`. Scores are still valid. |
| `PermissionError` on CSV | Close file in Excel, re-run |
| Score seems too low | Check SAP multiplier activation (TRUE_SAP_KEYS < 30) |
| Candidate file not found | Verify slug or use full path |

### Understanding AI_ANALYSIS Status Columns

The AI_ANALYSIS CSV files have two modes:

**Mode 1: With Curated Evidence** (requires manual work)
- Status column shows: ✅ (met), ⚠️ (partial), ❌ (gap)
- Candidate assessment shows detailed evidence from CV
- Requires populating `fitcheck_evidence` in candidate JSON

**Mode 2: Without Curated Evidence** (default, automatic)
- Status column shows: "N/A"
- Candidate assessment shows: "Evidence not curated for this role"
- **This is normal** - the scoring system still works using competencies/deliverables
- The overall score (shown in METADATA row) is still accurate

**Current State**: All candidates use Mode 2 (automatic scoring without manual evidence curation). The scores are valid and reliable - the "N/A" status simply means we haven't manually documented which CV sentences prove each requirement.

**To enable Mode 1**: Add detailed evidence to the candidate JSON's `fitcheck_evidence` section (see Step 5 in Standard Workflow).

---

## Anti-Patterns

❌ Manual CV analysis instead of running script
❌ Creating custom analysis formats
❌ Asking clarifying questions when procedure is clear
❌ Suggesting system improvements mid-task

✅ Run the script. System is source of truth.

---

## Development History

### Person-Days Verification Tool (2026-04-16)

**Purpose**: Verify candidates meet RFP requirement "X person-days in last Y years"

**Test Case**: Amani Sbaa, Role #23 (SQL Server DBA)
- Calculated: 270 person-days
- Threshold: 200
- Status: PASS

**Key Learnings**:
1. Markdown extraction works (handles French characters)
2. Keyword matching is 80% solution (brittle but effective)
3. Time window logic needs documentation (overlap vs pro-rate)
4. Person-days = effort, not duration
5. Role matching needs competency-based approach (not keywords)

**Critical Gap Identified**: Current scoring cannot verify person-days thresholds → System compliance risk.

**Recommendation**: Implement evidence-based verification layer before final hiring decisions. Current scores are necessary for filtering, not sufficient for selection.

### Iteration Improvements Plan

**Phase 1: Core Improvements**
- Competency-based matching (use role profiles)
- Load all role requirements from CSV
- Integrate with scoring engine

**Phase 2: Enhanced Features**
- Confidence scoring (weighted person-days)
- Pro-rated time windows
- Validation suite

**Phase 3: Advanced Features**
- NLP-based matching (semantic similarity)
- Multi-role verification
- Compliance dashboard

**Status**: Prototype complete, ready for integration and scaling.

---

## Version History

- 2026-04-17: Consolidated documentation (SKILL + DEVELOPMENT_HISTORY → README)
- 2026-04-16: Added DOCX to Markdown extraction tool
- 2026-04-16: Added PDF report generation
- 2026-04-14: Initial operational guide