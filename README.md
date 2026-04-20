# SAAQ Role Matching System - Complete Guide

**Version**: 1.0.1 (2026-04-17)
**Automated candidate-to-job scoring pipeline for 50 IT roles in the SAAQ CRW87206 staffing RFP.**

---

## ⚠️ IMPORTANT: Agent Instructions

**If you are an LLM agent working on this project, you MUST read [`.bob/skills/README.md`](.bob/skills/README.md) FIRST.**

That file contains:
- How to use the skill system correctly
- Token efficiency strategies
- Workflow execution rules
- Common mistakes to avoid

**DO NOT** improvise workflows or skip documented procedures. The skills system is designed for step-by-step execution with just-in-time documentation loading.

---

## Table of Contents

1. [Quick Start (5 Minutes)](#quick-start-5-minutes)
2. [What This System Does](#what-this-system-does)
3. [How It Works](#how-it-works)
4. [System Requirements](#system-requirements)
5. [Project Structure](#project-structure)
6. [Step-by-Step Guide](#step-by-step-guide)
7. [Competency Reference (58 Keys)](#competency-reference-58-keys)
8. [Deliverable Types (12 Keys)](#deliverable-types-12-keys)
9. [Scoring Model](#scoring-model)
10. [SAP Penalty System](#sap-penalty-system)
11. [Output Files](#output-files)
12. [Common Commands](#common-commands)
13. [Troubleshooting](#troubleshooting)
14. [Technical Architecture](#technical-architecture)
15. [Tips & Best Practices](#tips--best-practices)
16. [Available Skills](#available-skills)

---

## Quick Start (5 Minutes)

### Prerequisites
- Python 3.11+ (no external packages needed)
- Candidate CV (PDF or DOCX)
- 2-4 hours for complete analysis

### Setup Steps

```bash
# 1. Extract CV text to Candidates/ folder
# Place CV and create extracted text file

# 2. Create candidate JSON from template
cd Analysis/candidates
cp template.json jane.json
# Edit jane.json with competency scores (0-100)

# 3. Run scoring
cd ..
python run_candidate.py jane

# 4. Review output
# Open Final/SCORE_JANE_DOE.csv

# 5. Add detailed evidence for top roles
# Edit candidates/jane.json, add fitcheck_evidence

# 6. Generate detailed reports
python run_candidate.py jane --user-role 8

# 7. Generate executive positioning report (NEW - 2026-04-17)
python generate_executive_report.py jane --top-role
```

---

## What This System Does

### Core Functionality
- **Scores candidates** (0-100) against 50 technical roles using evidence-based CV analysis
- **Weighted scoring**: 45% skills, 30% experience, 15% deliverables, 10% seniority
- **SAP penalty system**: Adjusts scores based on SAP experience gaps
- **Detailed evidence tracking**: Maps CV content to role requirements
- **CSV/PDF/Markdown reports**: All roles ranked + detailed analysis + executive positioning

### Key Features
- ✅ **Evidence-based** - No inflation, CV-traceable only
- ✅ **58 competency keys** - Strategic, architecture, analytics, SAP, leadership
- ✅ **50 role profiles** - All roles from SAAQ RFP with scoring weights
- ✅ **5 output formats** - CSV (ranked/detailed), PDF (professional), Markdown (executive)
- ✅ **Validation system** - Catches errors in JSON structure

### Score Tiers

| Score | Tier | Meaning |
|-------|------|---------|
| 85-100 | **STRONG FIT** | Excellent match, minimal gaps |
| 70-84 | **MODERATE FIT** | Good match, some ramp-up needed |
| 0-69 | **NOT RECOMMENDED** | Significant gaps, not suitable |

---

## How It Works

### Data Flow

```
CV (PDF/DOCX)
    ↓ Manual extraction
CV Text (.txt)
    ↓ Manual analysis
Competency Scores (0-100)
    ↓ JSON file creation
candidate.json
    ↓ run_candidate.py
Output Files
    ├─ SCORE_*.csv (all 50 roles ranked)
    ├─ AI_ANALYSIS_*.csv (best role detailed)
    ├─ USER_ANALYSIS_*.csv (chosen role detailed)
    ├─ *.pdf (professional report)
    └─ EXECUTIVE_REPORT_*.md (positioning one-pager)
```

### Processing Pipeline

1. **Extract CV Text** - Convert PDF/DOCX to plain text
2. **Score Competencies** - Analyze CV, score 58 competencies (0-100)
3. **Create JSON Profile** - Use template, fill with scores
4. **Run Scorer** - Execute `run_candidate.py`
5. **Review Top Roles** - Check `SCORE_*.csv` for best matches
6. **Curate Evidence** - Add detailed evidence for top 2-3 roles
7. **Generate Reports** - Run with `--user-role` for detailed CSV/PDF
8. **Executive Positioning** - Run `generate_executive_report.py` for Markdown one-pager

### Report Formats

**PDF Reports** (2026-04-16): Automatic with `--user-role` flag
- Executive-level design, rich tables, MET/PROVEN/GAP indicators
- Filename: `<Candidate> - <Role Summary> (<DateTime>).pdf`
- Requires: `pip install reportlab`

**Executive Reports** (2026-04-17): Markdown one-pagers via `generate_executive_report.py`
- Score breakdown, strengths/gaps, SAP risk assessment
- Ramp-up estimates, Go/No-Go recommendations, alternative roles
- Filename: `EXECUTIVE_REPORT_<CANDIDATE>_ROLE_<X>.md`
- No dependencies (Python stdlib only)

---

## System Requirements

- **Python**: 3.11 or higher
- **Dependencies**: None (uses Python standard library only)
- **OS**: Windows, macOS, Linux
- **Disk Space**: < 10 MB (excluding CVs)
- **Memory**: < 50 MB during execution
- **Runtime**: < 1 second per candidate

---

## Project Structure

```
202604-SAAQ/
├── README.md                      ← This file
│
├── Analysis/                      ← Core system
│   ├── run_candidate.py           ← Main entry point
│   ├── candidate_store.py         ← Data validation & loading
│   ├── role_matching_engine.py    ← Scoring engine + 50 role profiles
│   ├── README.md                  ← Operational guide
│   ├── CURRENT_BASELINE.md        ← Version control
│   ├── candidates/                ← Candidate data (JSON)
│   │   ├── template.json          ← Template for new candidates
│   │   ├── jaime.json             ← Example candidate
│   │   └── ...
│   └── Final/                     ← Output CSVs (auto-created)
│       ├── SCORE_*.csv            ← All 50 roles ranked
│       ├── AI_ANALYSIS_*.csv      ← Best role detailed analysis
│       └── USER_ANALYSIS_*.csv    ← User-specified role analysis
│
├── Candidates/                    ← Raw CVs + extracted text
│   ├── *.pdf / *.docx             ← Original CVs
│   └── *_extracted.txt            ← Extracted CV text
│
├── Roles/                         ← Role definitions from RFP
│   ├── SAAQ CRW87206 JUIN Cahier profils.pdf
│   ├── SAAQ CRW87206 JUIN Cahier profils_extracted.txt
│   └── SAAQ_Roles_v2.csv          ← 50 role definitions (structured)
│
└── Archive/                       ← Historical outputs (superseded)
```

---

## Step-by-Step Guide

### Step 1: Extract CV Text (5 minutes)

Place the candidate's CV in `Candidates/` folder and extract all text:

```
Candidates/
  Jane_Doe_CV.pdf
  Jane_Doe_CV_extracted.txt  ← Create this
```

**Extraction Methods**:
- **PDF**: Use Adobe Reader > File > Save As Text, or `pdftotext`
- **DOCX**: Open in Word > Save As > Plain Text (.txt)

**CRITICAL**: Extract **ALL** text. Every line matters for competency mapping.

---

### Step 2: Analyze CV and Score Competencies (1-2 hours)

Read the extracted CV thoroughly. For each of the 58 competency keys, assign a score from 0-100 based **ONLY** on documented CV evidence:

| Score | Meaning | Example |
|-------|---------|---------|
| 100 | Core daily practice for years | "Led EA practice for 6 years at IBM" |
| 70-85 | Solid but secondary | "Used Python regularly but not primary focus" |
| 40-60 | Moderate exposure | "Some production use but limited depth" |
| 10-30 | Minimal or adjacent | "Mentioned once in passing" |
| 0 | No evidence | Not mentioned in CV |

**RULES**:
- **Never inflate scores**
- If CV doesn't mention it → score 0
- If mentioned once in passing → 10-20
- Only score 100 for competencies clearly central to candidate's career

---

### Step 3: Create Candidate JSON File (10 minutes)

Copy template and fill with candidate data:

```bash
cd Analysis/candidates
cp template.json jane.json
```

Edit `jane.json`:

```json
{
  "name": "Jane Doe",
  "total_it_years": 15,
  "recent_years": 5,
  "competencies": {
    "enterprise_architecture": 85,
    "information_governance": 90,
    "data_governance": 80,
    ...
  },
  "deliverables_proven": {
    "strategic_plans": 70,
    "governance_policies": 85,
    ...
  },
  "fitcheck_evidence": {}
}
```

**Important**:
- Keep ALL 58 competency keys and ALL 12 deliverable keys (even if 0)
- `total_it_years`: Total years in IT
- `recent_years`: Years in most recent intensive role

---

### Step 4: Run Initial Scoring (1 minute)

```bash
cd Analysis
python run_candidate.py jane
```

**Output**:
```
  ROLE MATCHING  --  Jane Doe
==========================================================================================
RK   ID  SCORE  SKILLS    EXP  SAP          ROLE
 1    8   82.3    89.5   78.0  context      Gouvernance de l'information
 2    3   78.1    85.2   72.0  context      Stratégies analytiques
 3    4   75.4    82.1   68.0  functional   Analytique avancée
...
```

**Files Created**:
- `Final/SCORE_JANE_DOE.csv` - All 50 roles ranked

**Review the top 3-5 roles** - these are candidates for detailed evidence curation.

---

### Step 5: Curate Detailed Evidence (1-2 hours)

For roles you want detailed analysis on, add curated evidence to the JSON file by comparing CV content against role requirements from `Roles/SAAQ_Roles_v2.csv`.

**Evidence Format**:

```json
{
  "fitcheck_evidence": {
    "8": {
      "activites": [
        {
          "requirement": "Identifier les objectifs stratégiques de l'organisation liés aux données",
          "assessment": "✅ Led data strategy initiatives at Company X (2020-2023), defining measurable objectives for data governance aligned with business priorities."
        },
        {
          "requirement": "Analyser les besoins en gouvernance des données",
          "assessment": "⚠️ Conducted data readiness assessments but limited to single department scope, not enterprise-wide."
        }
      ],
      "biens_livrables": [
        {
          "requirement": "Plans stratégiques",
          "assessment": "✅ Authored 3-year data governance roadmap adopted by executive team at Company X."
        }
      ],
      "attentes": [
        {
          "requirement": "Posséder un minimum de douze (12) années d'expérience en TI",
          "status": "✅",
          "assessment": "15 years total IT experience (2008-present)."
        },
        {
          "requirement": "Posséder un minimum de dix (10) années d'expérience à titre de conseiller en architecture d'entreprise",
          "status": "❌",
          "assessment": "Only 5 years documented as EA consultant (2018-2023). Does not meet 10-year requirement."
        }
      ]
    }
  }
}
```

**Evidence Rules**:
1. `activites` and `biens_livrables` assessments MUST start with ✅, ⚠️, or ❌
2. `attentes` must have `status` field with ✅, ⚠️, or ❌
3. Every claim must be traceable to specific CV content (dates, companies, projects)
4. **Never fabricate evidence** - if CV doesn't support it, mark ❌
5. Use ⚠️ for partial matches
6. Copy requirement text exactly from `Roles/SAAQ_Roles_v2.csv`

---

### Step 6: Re-Run with Evidence (1 minute)

```bash
python run_candidate.py jane --user-role 8
```

**Output**:
- `SCORE_JANE_DOE.csv` - Refreshed scores
- `AI_ANALYSIS_JANE_DOE_ROLE_8.csv` - Best scored role WITH evidence
- `USER_ANALYSIS_JANE_DOE_ROLE_8.csv` - Specific role you chose

---

### Step 7: Verify Outputs (10 minutes)

Open CSV files in `Analysis/Final/`. Each analysis CSV has:

| Column | Content |
|--------|---------|
| `section` | METADATA, Activités principales, Biens livrables, Exigences minimales |
| `requirement` | The RFP requirement text |
| `status` | ✅, ⚠️, ❌, or N/A |
| `candidate_assessment` | Evidence-based justification |

**Verify**: No rows show "N/A" for curated roles (means evidence is missing).

---

## Competency Reference (58 Keys)

### Strategic & Governance (8 keys)
- `enterprise_architecture` - EA frameworks, strategic alignment
- `information_governance` - Data governance, information management
- `data_governance` - Data quality, metadata, stewardship
- `strategic_planning` - Multi-year roadmaps, strategic initiatives
- `policy_procedure_development` - Policy authoring, SOP creation
- `governance_frameworks` - COBIT, TOGAF, governance models
- `compliance_controls` - Regulatory compliance, audit controls
- `risk_management` - Risk assessment, mitigation strategies

### Architecture (5 keys)
- `solution_architecture` - End-to-end solution design
- `decision_architecture` - Decision frameworks, ADRs
- `data_architecture` - Data modeling, data flows
- `integration_architecture` - API design, integration patterns
- `cloud_architecture` - Cloud platforms (AWS, Azure, GCP)

### Analytics & AI (7 keys)
- `advanced_analytics` - Statistical analysis, data science
- `ai_ml` - Machine learning, AI model development
- `generative_ai` - LLMs, GenAI applications
- `predictive_modeling` - Forecasting, predictive analytics
- `bi_dashboards` - Power BI, Tableau, reporting
- `data_warehousing` - DW design, dimensional modeling
- `etl_concepts` - ETL workflows, data pipelines

### Business & Process (7 keys)
- `business_process_analysis` - Process mapping, BPM
- `requirements_gathering` - Requirements elicitation, documentation
- `stakeholder_facilitation` - Workshop facilitation, alignment
- `executive_communication` - C-suite presentations, executive docs
- `change_management` - Change strategy, adoption planning
- `project_management` - PM methodologies, delivery management
- `agile_delivery` - Scrum, Kanban, Agile practices

### Data / Technical (3 keys)
- `sql` - SQL querying, database design
- `python` - Python programming, scripting
- `data_quality_frameworks` - DQ assessment, remediation

### Leadership (3 keys)
- `team_leadership` - Team management, people leadership
- `practice_scaling` - Practice building, scaling teams
- `mentoring` - Coaching, knowledge transfer

### SAP Adjacent (4 keys - transferable, NOT hands-on SAP)
- `sap_data_architecture_adjacent` - Data architecture concepts applicable to SAP
- `sap_analytics_adjacent` - Analytics concepts applicable to SAP BI
- `sap_governance_adjacent` - Governance concepts applicable to SAP
- `sap_process_consulting_adjacent` - Process consulting transferable to SAP

### SAP Hands-On (6 keys - TRUE SAP execution)
- `sap_abap` - ABAP programming
- `sap_basis_admin` - BASIS administration
- `sap_hana_dba` - HANA database administration
- `sap_modules_implementation` - SAP module configuration
- `sap_solman` - Solution Manager
- `sap_grc_tool` - GRC tool administration

### Other Specialized (9 keys)
- `opentext_products` - OpenText product administration
- `sql_server_dba` - SQL Server DBA
- `idms_db2` - IDMS/DB2 administration
- `capacity_availability_mgmt` - Capacity planning, availability management
- `itil_process_mgmt` - ITIL processes
- `background_job_mgmt` - Job scheduling, batch processing
- `incident_problem_mgmt` - Incident/problem management
- `service_level_mgmt` - SLA management

---

## Deliverable Types (12 Keys)

### Strategic & Governance
- `strategic_plans` - Multi-year strategic plans, roadmaps
- `governance_policies` - Policies, standards, procedures
- `business_cases` - Business case documents, ROI analysis

### Architecture & Technical
- `architecture_documents` - Architecture diagrams, ADRs, design docs
- `data_models` - Conceptual/logical/physical data models
- `specifications_technical` - Technical specifications, design specs

### Analytics & Reporting
- `dashboards_reports` - BI dashboards, executive reports
- `executive_presentations` - Executive-level presentations, decks

### Process & Operations
- `process_maps` - Process flows, BPMN diagrams
- `operational_procedures` - SOPs, operational guides
- `test_strategies` - Test plans, test cases
- `training_materials` - Training docs, user guides

---

## Scoring Model

### Score Components (Weighted)

```
Total Score = (Skills × 45%) + (Experience × 30%) + 
              (Deliverables × 15%) + (Seniority × 10%)
```

### Skills Score Calculation

1. **Weighted average**: primary competencies × 2, secondary × 1
2. **Apply SAP multiplier** if `max(TRUE_SAP_KEYS) < 30`
3. **Return final score**

```python
raw_score = weighted_avg(primary_keys × 2, secondary_keys × 1)
final_score = raw_score × SAP_skills_multiplier
```

### Experience Score Calculation

1. **Base score**: 100 if years ≥ min_years, proportional otherwise
2. **Add recency bonus**: +8 if recent_years ≥ 5, else +4
3. **Subtract SAP depth penalty**
4. **Subtract OpenText penalty** (-70) if required
5. **Clamp to 0-100**

```python
base = 100 if total_years >= min_years else proportional
recency_bonus = 8 if recent_years >= 5 else 4
penalty = SAP_DEPTH_PENALTY[sap_depth] + (70 if opentext_required else 0)
final = clamp(base + recency_bonus - penalty, 0, 100)
```

### Deliverables Score

Average of candidate's proven deliverable scores for role's required deliverables.

### Seniority Score

Average of role level score (EXPERT=100, SÉNIOR=95, INTERMÉDIAIRE=85) and candidate's team_leadership score.

---

## SAP Penalty System

### Why Penalties Exist

SAAQ's entire data landscape is SAP-centric. Even advisory/strategic roles require ecosystem fluency. The penalty system reflects:

1. **Ramp-up time** - Learning SAP ecosystem takes 2-6 months
2. **Ecosystem specificity** - SAP patterns differ from other platforms
3. **Operational risk** - Non-SAP candidates need more support
4. **Market reality** - SAAQ prefers SAP-experienced candidates

### Penalty Activation

**Skills Multiplier** activates when:
```python
max(candidate["competencies"][k] for k in TRUE_SAP_KEYS) < 30
```

**TRUE_SAP_KEYS** (genuine SAP hands-on):
- `sap_abap`
- `sap_basis_admin`
- `sap_hana_dba`
- `sap_modules_implementation`
- `sap_solman`
- `sap_grc_tool`

### Penalty Tables

**Skills Multiplier** (applied when no true SAP experience):

| SAP Depth | Multiplier | When Applied |
|-----------|------------|--------------|
| none | 1.00 | No SAP needed |
| context | 0.80 | SAP is backdrop; advisory/strategy roles |
| functional | 0.78 | SAP process/config knowledge needed |
| technical | 0.65 | BW/DS/HANA tooling required |
| core | 0.45 | ABAP/BASIS/HANA DBA - effectively disqualifying |

**Experience Penalties**:

| SAP Depth | Penalty | Impact |
|-----------|---------|--------|
| none | 0 | No penalty |
| context | -22 | Moderate impact |
| functional | -30 | Significant impact |
| technical | -50 | Severe impact |
| core | -65 | Disqualifying |

**OpenText Penalty**: -70 points (hard gap, near-disqualifying)

### Example Impact

**Candidate**: Strong governance skills (90/100 avg), no SAP experience
**Role #8**: Gouvernance de l'information (sap_depth="context")

**Without penalties**:
- Skills: 90 × 0.45 = 40.5
- Experience: 100 × 0.30 = 30.0
- Total: ~85 (STRONG FIT)

**With penalties**:
- Skills: (90 × 0.80) × 0.45 = 32.4
- Experience: (100 - 22) × 0.30 = 23.4
- Total: ~72 (MODERATE FIT)

**Impact**: 13-point reduction, tier drop from STRONG to MODERATE.

---

## Output Files

### 1. SCORE_*.csv

**All 50 roles ranked by fit score**

**Columns**:
- `role_id` - Role identifier (1-50)
- `role_name` - French role title
- `niveau` - EXPERT | SÉNIOR | INTERMÉDIAIRE
- `total_score` - Weighted total (0-100)
- `skills_score` - Skills component (0-100)
- `experience_score` - Experience component (0-100)
- `deliverables_score` - Deliverables component (0-100)
- `seniority_score` - Seniority component (0-100)
- `sap_depth` - none | context | functional | technical | core
- `opentext_required` - true | false
- `min_years` - Minimum years required
- `activites_principales` - Pipe-separated activities
- `biens_livrables` - Pipe-separated deliverables
- `exigences_minimales` - Pipe-separated requirements

**Sorted**: Descending by `total_score`

### 2. AI_ANALYSIS_*.csv

**Best role with curated evidence**

**Columns**:
- `section` - METADATA | Activités principales | Biens livrables | Exigences minimales
- `requirement` - Requirement text from RFP
- `status` - ✅ | ⚠️ | ❌ | N/A
- `candidate_assessment` - Evidence-based justification

**Encoding**: UTF-8 with BOM (for Excel compatibility)

**METADATA row**:
- `requirement`: Candidate name
- `status`: Score/100
- `candidate_assessment`: Role info + tier

**Evidence rows**:
- If `fitcheck_evidence` exists: Curated assessments
- If not: "Evidence not curated for this role" (N/A status)

### 3. USER_ANALYSIS_*.csv

**User-specified role analysis**

Same format as AI_ANALYSIS, but for the role specified with `--user-role` flag.
### 4. PDF Report (NEW - 2026-04-16)

**Professional executive-level PDF report**

**Filename**: `<Candidate Name> - <Role Summary> (<DateTime>).pdf`

**Generated**: Automatically when using `--user-role` flag

**Content**:
- **Page 1 - Executive Summary**:
  - Candidate profile overview
  - Target role information
  - Overall assessment with color-coded scoring
  - Detailed score breakdown table
  
- **Page 2+ - Detailed Assessment** (if evidence curated):
  - Activités Principales table (all activities with MET/PARTIAL/GAP)
  - Biens Livrables table (all deliverables with PROVEN status)
  - Exigences Minimales table (all requirements with assessments)

**Design Features**:
- Professional color scheme (dark blue, medium blue, light blue)
- No emojis (replaced with MET/PROVEN/GAP indicators)
- Rich visual tables with proper spacing
- Executive summary level presentation
- Clear evidence mapping

**Requirements**: `reportlab` library (auto-installed via pip)


---

## Common Commands

### Score All Roles (No Evidence)
```bash
cd Analysis
python run_candidate.py jane
```
**Output**: `Final/SCORE_JANE_DOE.csv`

### Score + Detailed Analysis for Specific Role
```bash
python run_candidate.py jane --user-role 8
```
**Output**: 
- `Final/SCORE_JANE_DOE.csv`
- `Final/AI_ANALYSIS_JANE_DOE_ROLE_8.csv`
- `Final/USER_ANALYSIS_JANE_DOE_ROLE_8.csv`

### Use Explicit JSON Path
```bash
python run_candidate.py candidates/jane.json --user-role 23
```

### Score Multiple Roles (Run Separately)
```bash
python run_candidate.py jane --user-role 8
python run_candidate.py jane --user-role 3
python run_candidate.py jane --user-role 4
```

---

## Troubleshooting

| Problem | Cause | Fix |
|---------|-------|-----|
| All rows show "N/A" | No `fitcheck_evidence` for that role | Curate evidence (Step 5), re-run |
| `PermissionError` on CSV | File open in Excel | Close the file in Excel, re-run |
| Role not found in results | `role_id` not in `SAAQ_Roles_v2.csv` | Verify role_id exists in the source CSV |
| Score seems too low | SAP multiplier active | Check if candidate has TRUE_SAP_KEYS ≥ 30 |
| Candidate validation error | Wrong key name or malformed evidence item | Compare against `candidates/template.json` |
| Candidate file not found | Wrong slug or path | Use `python run_candidate.py jane` or `python run_candidate.py candidates/jane.json` |
| Low scores across all roles | Competency scores too conservative | Review scoring - be honest but not overly harsh |
| "N/A" in analysis CSV | Evidence not curated for that role | Add `fitcheck_evidence` for that role_id |

---

## Technical Architecture

### Core Components

#### 1. `Analysis/run_candidate.py` - Main Entry Point
**Purpose**: Generic runner that orchestrates the entire scoring and analysis pipeline.

**Key Functions**:
- `main()` - Entry point, handles CLI arguments
- `print_summary()` - Displays top 15 roles in terminal
- `generate_analysis_csv()` - Creates detailed fit-check CSV reports

**Workflow**:
1. Load candidate data from JSON
2. Override `engine.CANDIDATE` global with loaded candidate
3. Score all 50 roles
4. Save `SCORE_*.csv` with all roles ranked
5. Generate `AI_ANALYSIS_*.csv` for best role with curated evidence
6. If `--user-role` specified, generate `USER_ANALYSIS_*.csv`

#### 2. `Analysis/candidate_store.py` - Data Validation & Loading
**Purpose**: Canonical candidate schema, validation, and JSON loading.

**Key Functions**:
- `load_candidate(ref, base_dir)` - Load and validate candidate JSON
- `normalize_candidate_payload()` - Validate and normalize candidate data
- `empty_candidate_template()` - Generate empty template structure

**Validation Rules**:
1. All competency keys must be in `COMPETENCY_KEYS`
2. All deliverable keys must be in `DELIVERABLE_KEYS`
3. All scores must be 0-100
4. Evidence assessments must start with ✅, ⚠️, or ❌
5. Evidence structure must match schema

#### 3. `Analysis/role_matching_engine.py` - Scoring Engine
**Purpose**: Contains all 50 role profiles, scoring logic, and penalty calculations.

**Key Data Structures**:
- `ROLE_PROFILES` - 50 role definitions with competencies and weights
- `SAP_DEPTH_PENALTY` - Experience penalties by SAP depth
- `SAP_SKILLS_MULTIPLIER` - Skills reduction by SAP depth
- `TRUE_SAP_KEYS` - Keys representing genuine SAP hands-on

**Key Functions**:
- `score_skills(role_id)` - Calculate skills score (0-100)
- `score_experience(role_id)` - Calculate experience score (0-100)
- `score_deliverables(role_id)` - Calculate deliverables score (0-100)
- `score_seniority(role_id)` - Calculate seniority score (0-100)
- `calculate_score(role_id)` - Calculate total weighted score
- `analyze_all_roles(csv_path)` - Score all 50 roles

#### 4. `Roles/SAAQ_Roles_v2.csv` - Role Definitions
**Purpose**: Source data for all 50 roles from the SAAQ RFP.

**Structure**:
```csv
role_id,role_name,niveau,pdf_page,activites_principales,biens_livrables,exigences_minimales
```

**Key Fields**:
- `role_id` (1-50) - Unique role identifier
- `activites_principales` - Pipe-separated (|) list of main activities
- `biens_livrables` - Pipe-separated (|) list of required deliverables
- `exigences_minimales` - Pipe-separated (|) list of minimum requirements

#### 5. `Analysis/candidates/<firstname>.json` - Candidate Data
**Purpose**: Stores candidate competency scores and curated evidence.

**Schema**:
```json
{
  "name": "string",
  "total_it_years": number,
  "recent_years": number,
  "competencies": {
    "<competency_key>": number (0-100)
  },
  "deliverables_proven": {
    "<deliverable_key>": number (0-100)
  },
  "fitcheck_evidence": {
    "<role_id>": {
      "activites": [...],
      "biens_livrables": [...],
      "attentes": [...]
    }
  }
}
```

---

## Tips & Best Practices

### For Accurate Scoring

1. **Read the entire CV** before scoring - context matters
2. **Be conservative** - only score high (70+) for proven, repeated competencies
3. **Document evidence** - note which CV sections support each score
4. **Check dates** - recent experience (last 5 years) carries more weight
5. **Verify deliverables** - only score high if candidate has actually produced that type of document
6. **SAP reality check** - if candidate has no SAP experience, expect low scores on SAP-heavy roles
7. **OpenText reality check** - OpenText roles require hands-on product experience (usually disqualifying without it)

### For Evidence Curation

1. **Copy requirements exactly** from `SAAQ_Roles_v2.csv`
2. **Be specific** - include dates, companies, project names
3. **Be honest** - mark ❌ if CV doesn't support the requirement
4. **Use ⚠️ for partial matches** - explain what's missing
5. **Trace every claim** - reference specific CV sections
6. **Focus on top 3 roles** - don't waste time on low-scoring roles

### For Best Results

1. **Extract complete CV text** - every line matters
2. **Score all 58 keys** - even if 0, keep them in JSON
3. **Run initial scoring first** - identify top roles before curating evidence
4. **Curate evidence incrementally** - start with top role, then add others
5. **Verify outputs** - check for "N/A" rows in analysis CSVs
6. **Keep backups** - save candidate JSON files regularly

---

## Known Limitations

1. **Manual CV extraction** - No automated PDF/DOCX parsing
2. **Manual competency scoring** - Requires human judgment
3. **French-only** - Role definitions are in French
4. **SAP-centric** - Heavily penalizes non-SAP candidates
5. **No fuzzy matching** - Exact key names required
6. **No version tracking** - No built-in versioning of candidate data

---

## Future Enhancements

- Automated CV parsing (PDF/DOCX → text)
- LLM-assisted competency scoring
- Multi-language support (English translations)
- Web interface (browser-based UI)
- Database backend (SQLite/PostgreSQL)
- Batch processing (multiple candidates)
- Visualization (charts and graphs)
- REST API for integration

---

## Available Skills

### SAAQ Cross-Validator (v1.0.1)

**Purpose**: Validate candidate scoring consistency through blind re-analysis and delta reporting.

**Status**: ⚠️ Architecture Flawed - Use for error detection only

**Location**: [`.bob/skills/saaq-cross-validator/`](.bob/skills/saaq-cross-validator/)

**When to Use**:
- User requests "validate scoring for candidate X"
- Need to detect gross scoring inconsistencies
- Calibrating scorer behavior
- Identifying unclear rubrics

**Known Limitation**: v1.0.0 has single-session context contamination (79.3% exact matches indicate anchoring bias). Measures consistency, NOT reliability.

**Fix Planned**: v1.1.0 dual-session architecture (in progress)

**Documentation**:
- [Skill README](.bob/skills/saaq-cross-validator/README.md) - Complete documentation
- [SKILL.md](.bob/skills/saaq-cross-validator/SKILL.md) - Executable workflow

---

## Version History

### v1.0.1 (2026-04-17)
- Added agent instructions section with mandatory skills README reference
- Documented cross-validator skill (v1.0.1)
- Consolidated documentation structure
- Added process hook explanation to Analysis/README.md

### v1.0.0 (2026-04-14)
- Initial release with complete documentation
- 50 role profiles from SAAQ RFP
- Evidence-based scoring system
- SAP penalty system
- JSON-based candidate workflow
- Complete consolidated documentation

---

## Support

**Getting Started?**
1. Follow [Quick Start](#quick-start-5-minutes) section
2. Read [Step-by-Step Guide](#step-by-step-guide)
3. Reference [Competency Reference](#competency-reference-58-keys)
4. Check [Troubleshooting](#troubleshooting) for common issues

**Questions?**
- Review this README thoroughly
- Check example files in `Analysis/candidates/`
- Check `Archive/` for historical examples
- Review `Analysis/README.md` for operational details

---

## License & Attribution

This system was developed for the SAAQ CRW87206 staffing RFP.
All role definitions are sourced from the official RFP document.

---

**Ready to start?** → Go to [Quick Start](#quick-start-5-minutes)