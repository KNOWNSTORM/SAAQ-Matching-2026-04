---
name: SAAQ Cross-Validator
description: Validate candidate scoring reliability through blind re-analysis and delta reporting.
---

# SAAQ Cross-Validator Skill

**Version**: 1.0.1
**Status**: ⚠️ ARCHITECTURE FLAWED - Use for error detection only
**Last Updated**: 2026-04-17

---

## ⚠️ CRITICAL LIMITATION

**This workflow has a fundamental independence flaw.** The single-session design allows context contamination, compromising blind scoring. Test results (Sasan, 2026-04-17) showed 79.3% exact matches - suspiciously high, indicating anchoring bias.

**What This Measures**: Scoring consistency (agreement between assessments)
**What This Does NOT Measure**: Scoring accuracy or true inter-rater reliability

**Appropriate Use**: Detect gross scoring errors, calibrate scorers, identify unclear rubrics
**Inappropriate Use**: Claim "validated" or "reliable" scores, sole basis for hiring decisions

**See**: [LIMITATIONS.md](LIMITATIONS.md) for full details
**Fix Planned**: Dual-session architecture in v1.1.0 ([SOLUTION_DESIGN.md](SOLUTION_DESIGN.md))

---

## When to Use This Skill

Activate when the user requests:
- "Validate scoring for candidate X" (detects inconsistencies, not validates accuracy)
- "Cross-check competency scores for [candidate]" (measures agreement, not correctness)
- "Run reliability analysis on [candidate]" (consistency check, not reliability proof)
- "Second opinion on [candidate] scoring" (identifies variances for review)

## Workflow

<Steps>
<Step>
**Verify Prerequisites**

Check required files exist:
```bash
# Original candidate JSON
ls Analysis/candidates/{candidate_slug}.json

# CV markdown (from extract_cv_to_md.py)
ls Analysis/candidates/{candidate_slug}_CV.md
```

If CV markdown doesn't exist:
```bash
python Analysis/extract_cv_to_md.py Analysis/candidates/{CV_filename}.docx
```

**CRITICAL**: Do NOT read the candidate JSON yet - this prevents scoring bias.

**⚠️ KNOWN ISSUE (v1.0.0)**: This instruction is insufficient. LLM context window may retain information from earlier in the conversation. True blindness requires separate session (v1.1.0).
</Step>

<Step>
**Blind Re-Analysis: Score Competencies**

Read ONLY the CV markdown:
```bash
# Read CV content
cat Analysis/candidates/{candidate_slug}_CV.md
```

Score all 58 competencies (0-100) based on CV evidence:

**Scoring Rubric**:
- **0**: No evidence in CV
- **10-30**: Minimal/adjacent mention
- **40-60**: Some exposure, limited depth
- **70-80**: Strong hands-on experience, multiple projects
- **85-100**: Expert level, core to career, extensive track record

**Competency Keys** (from `candidate_store.py`):
1. Strategic & Governance (8): enterprise_architecture, information_governance, data_governance, strategic_planning, policy_procedure_development, governance_frameworks, compliance_controls, risk_management
2. Architecture (5): solution_architecture, decision_architecture, data_architecture, integration_architecture, cloud_architecture
3. Analytics & AI (7): advanced_analytics, ai_ml, generative_ai, predictive_modeling, bi_dashboards, data_warehousing, etl_concepts
4. Business & Process (7): business_process_analysis, requirements_gathering, stakeholder_facilitation, executive_communication, change_management, project_management, agile_delivery
5. Data/Technical (3): sql, python, data_quality_frameworks
6. Leadership (3): team_leadership, practice_scaling, mentoring
7. SAP Adjacent (4): sap_data_architecture_adjacent, sap_analytics_adjacent, sap_governance_adjacent, sap_process_consulting_adjacent
8. SAP Hands-On (6): sap_abap, sap_basis_admin, sap_hana_dba, sap_modules_implementation, sap_solman, sap_grc_tool
9. Specialized (9): opentext_products, sql_server_dba, idms_db2, capacity_availability_mgmt, itil_process_mgmt, background_job_mgmt, incident_problem_mgmt, service_level_mgmt

Create re-analysis JSON:
```json
{
  "name": "{Candidate Name}",
  "reanalysis_date": "{ISO date}",
  "scorer": "Cross-Validator Skill",
  "competencies": {
    "enterprise_architecture": 75,
    "information_governance": 80,
    ...
  },
  "scoring_notes": {
    "enterprise_architecture": "Led EA practice 2020-2023 at Company X, TOGAF certified",
    ...
  }
}
```

Save as: `Analysis/validation/{candidate_slug}_reanalysis.json`
</Step>

<Step>
**Calculate Delta Metrics**

Load original candidate JSON:
```bash
cat Analysis/candidates/{candidate_slug}.json
```

For each competency, calculate:
```python
delta = reanalysis_score - original_score
abs_delta = abs(delta)
variance_flag = "HIGH" if abs_delta > 15 else "OK"
```

Generate delta matrix CSV with columns:
- competency_key
- original_score
- reanalysis_score
- delta (signed)
- abs_delta
- variance_flag
- original_evidence (if available)
- reanalysis_evidence

Calculate summary metrics:
```python
agreement_rate = (count where abs_delta <= 15) / 58 * 100
systematic_bias = mean(delta)
high_variance_count = count where abs_delta > 15
```

Save as: `Analysis/validation/{candidate_slug}_delta_matrix.csv`
</Step>

<Step>
**Generate Reliability Report**

Create markdown report with:

### 1. Executive Summary
```markdown
## Reliability Report: {Candidate Name}

**Analysis Date**: {ISO date}
**Agreement Rate**: {X}% ({interpretation})
**Systematic Bias**: {+/-X} points ({interpretation})
**High Variance Items**: {count} competencies

### Interpretation
- Agreement Rate 90-100%: Excellent reliability
- Agreement Rate 75-89%: Good reliability
- Agreement Rate 60-74%: Moderate - review needed
- Agreement Rate <60%: Poor - rescoring required

Systematic Bias:
- Positive: Original scores inflated
- Negative: Original scores deflated
- Near zero: No systematic bias
```

### 2. High Variance Competencies
For each competency where abs_delta > 15:
```markdown
#### {competency_key} (Delta: {delta})
- **Original Score**: {score} - "{evidence}"
- **Re-Analysis Score**: {score} - "{evidence}"
- **Recommended Action**: Review CV section [X], reconcile based on {rationale}
```

### 3. Agreement Distribution
```markdown
### Score Agreement Breakdown
- Perfect Match (delta = 0): {count}
- Close Agreement (|delta| 1-5): {count}
- Moderate Agreement (|delta| 6-15): {count}
- High Variance (|delta| 16-30): {count}
- Extreme Variance (|delta| > 30): {count}
```

### 4. Competency Category Analysis
```markdown
### Variance by Category
| Category | Avg |Delta| | High Variance Count |
|----------|-------------|---------------------|
| Strategic & Governance | {X} | {count} |
| Architecture | {X} | {count} |
| Analytics & AI | {X} | {count} |
...
```

Save as: `Analysis/validation/{candidate_slug}_reliability_report.md`
</Step>

<Step>
**Present Findings**

Use this format:

```markdown
## Cross-Validation Results: {Candidate Name}

### Overall Reliability: {TIER}
- **Agreement Rate**: {X}% ({Y}/58 competencies within ±15 points)
- **Systematic Bias**: {+/-X} points (original scores {inflated/deflated/neutral})
- **High Variance Items**: {count} competencies require review

### Key Findings:
{Summarize patterns - which categories have most variance, any systematic issues}

### Recommended Actions:
1. Review high-variance competencies (see report)
2. Reconcile scores using both perspectives + CV evidence
3. Update candidate JSON with reconciled scores
4. Re-run role matching if significant changes

### Output Files:
1. `Analysis/validation/{slug}_reanalysis.json` - Blind re-scoring
2. `Analysis/validation/{slug}_delta_matrix.csv` - Detailed comparison
3. `Analysis/validation/{slug}_reliability_report.md` - Full analysis
```
</Step>
</Steps>

## Critical Rules

**DO NOT:**
- ❌ Read original JSON before completing blind re-analysis
- ❌ Automatically reconcile scores (human judgment required)
- ❌ Assume high variance means original is wrong
- ❌ Skip evidence documentation in re-analysis
- ❌ Use re-analysis to replace original without review

**ALWAYS:**
- ✅ Complete blind scoring before seeing original
- ✅ Document evidence for each competency score
- ✅ Calculate all metrics (agreement rate, bias, variance)
- ✅ Flag high-variance items for human review
- ✅ Provide both perspectives in report

## Scoring Consistency Guidelines

**High Agreement (|delta| ≤ 5)**:
- Competency is well-defined and easy to score
- CV evidence is clear and unambiguous
- Both scorers interpreted rubric consistently

**Moderate Disagreement (|delta| 6-15)**:
- Acceptable variance, within normal range
- May reflect different weighting of evidence
- No action needed unless systematic pattern

**High Variance (|delta| > 15)**:
- Requires reconciliation
- Check if CV evidence was missed
- Verify rubric interpretation
- Consider if competency definition is ambiguous

## Reconciliation Process

When high variance detected:

1. **Review CV Evidence**: Re-read relevant sections
2. **Compare Justifications**: Understand both scoring rationales
3. **Apply Rubric**: Use scoring guidelines consistently
4. **Seek Third Opinion**: If still unclear, get additional input
5. **Document Decision**: Record reconciled score + rationale
6. **Update JSON**: Modify original candidate file

## Troubleshooting

**"CV markdown not found"**
→ Run `extract_cv_to_md.py` first to generate markdown

**"All scores identical"**
→ Scorer may have seen original JSON - restart blind analysis

**"Agreement rate suspiciously high (>95%)"**
→ Verify blind scoring was truly independent

**"Extreme variance (>30 points) on multiple items"**
→ Check if different CV versions were used, or rubric misunderstood

## Supporting Files

Reference for detailed guidance:
- `../saaq-candidate-analysis/scoring-rubric.md` - Competency scoring guidelines (shared)
- `variance-interpretation.md` - Delta analysis and agreement metrics
- `reconciliation-guide.md` - Step-by-step conflict resolution

## Success Criteria

✅ Blind re-analysis completed without seeing original JSON
✅ All 58 competencies scored with evidence
✅ Delta matrix generated with variance flags
✅ Reliability report produced with metrics
✅ High-variance items identified for review
✅ Findings presented with actionable recommendations