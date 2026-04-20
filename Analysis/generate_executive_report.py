"""
Executive One-Pager Report Generator for SAAQ Candidate Positioning

Generates Markdown reports for staffing plan managers and technical sales reps.
Provides realistic candidate positioning against SAAQ role requirements.

Usage:
    python generate_executive_report.py amani 23
    python generate_executive_report.py jaime --top-role
"""

import os
import sys
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from candidate_store import load_candidate
import role_matching_engine as engine


def generate_executive_report(candidate, result, all_results, output_path):
    """
    Generate executive one-pager report in Markdown format.
    
    Args:
        candidate: Candidate data dict
        result: Scored role result dict
        all_results: List of all scored roles (for alternatives)
        output_path: Output file path
    """
    rid = result["role_id"]
    score = result["total_score"]
    tier = engine._tier(score)
    
    # Determine tier color/emoji
    if score >= 85:
        tier_indicator = "🟢 STRONG FIT"
        recommendation = "RECOMMEND"
    elif score >= 70:
        tier_indicator = "🟡 MODERATE FIT"
        recommendation = "RECOMMEND WITH CONDITIONS"
    else:
        tier_indicator = "🔴 NOT RECOMMENDED"
        recommendation = "DO NOT RECOMMEND"
    
    # Calculate SAP impact
    sap_depth = result.get("sap_depth", "none")
    sap_penalty_exp = engine.SAP_DEPTH_PENALTY.get(sap_depth, 0)
    sap_multiplier = engine.SAP_SKILLS_MULTIPLIER.get(sap_depth, 1.0)
    
    # Check if candidate has any SAP experience
    has_sap = any(candidate["competencies"].get(k, 0) >= 30 
                  for k in engine.TRUE_SAP_KEYS)
    
    # Get top competencies
    top_comps = sorted(
        [(k, v) for k, v in candidate["competencies"].items() if v > 0],
        key=lambda x: x[1],
        reverse=True
    )[:10]
    
    # Get alternative roles (next 2 best)
    alternatives = [r for r in all_results[1:3] if r["role_id"] != rid]
    
    # Build report
    lines = []
    
    # Header
    lines.append(f"# Executive Positioning Report")
    lines.append(f"**SAAQ CRW87206 Staffing RFP**")
    lines.append("")
    lines.append(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"**Audience**: Staffing Plan Manager, Technical Sales Representative")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # Executive Summary
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(f"**Candidate**: {candidate['name']}")
    lines.append(f"**Experience**: {candidate['total_it_years']} years IT total, {candidate['recent_years']} years recent intensive")
    lines.append(f"**Target Role**: #{rid} - {result['role_name']}")
    lines.append(f"**Level**: {result['niveau']}")
    lines.append(f"**Overall Score**: {score:.1f}/100 {tier_indicator}")
    lines.append("")
    
    # Positioning statement
    if score >= 85:
        positioning = f"{candidate['name']} is an **excellent match** for this role with strong technical capabilities and relevant experience. Minimal ramp-up expected."
    elif score >= 70:
        positioning = f"{candidate['name']} is a **viable candidate** for this role with solid fundamentals. Some gaps exist but are manageable with proper onboarding."
    else:
        positioning = f"{candidate['name']} has **significant gaps** for this role. Consider alternative positions or extensive training program."
    
    lines.append(f"**Positioning**: {positioning}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # Fit Analysis
    lines.append("## Fit Analysis")
    lines.append("")
    
    # Score breakdown
    lines.append("### Score Breakdown")
    lines.append("")
    lines.append("| Component | Score | Weight | Contribution |")
    lines.append("|-----------|-------|--------|--------------|")
    lines.append(f"| **Skills** | {result['skills_score']:.1f}/100 | 45% | {result['skills_score'] * 0.45:.1f} |")
    lines.append(f"| **Experience** | {result['experience_score']:.1f}/100 | 30% | {result['experience_score'] * 0.30:.1f} |")
    lines.append(f"| **Deliverables** | {result['deliverables_score']:.1f}/100 | 15% | {result['deliverables_score'] * 0.15:.1f} |")
    lines.append(f"| **Seniority** | {result['seniority_score']:.1f}/100 | 10% | {result['seniority_score'] * 0.10:.1f} |")
    lines.append(f"| **TOTAL** | | | **{score:.1f}** |")
    lines.append("")
    
    # Strengths
    lines.append("### Key Strengths")
    lines.append("")
    for comp, score_val in top_comps[:5]:
        comp_display = comp.replace("_", " ").title()
        lines.append(f"- **{comp_display}**: {score_val}/100")
    lines.append("")
    
    # Gaps
    lines.append("### Critical Gaps")
    lines.append("")
    
    if not has_sap and sap_depth != "none":
        lines.append(f"- **SAP Experience**: No hands-on SAP experience (role requires `{sap_depth}` depth)")
        lines.append(f"  - Skills multiplier: {sap_multiplier:.2f}× (20-55% reduction)")
        lines.append(f"  - Experience penalty: -{sap_penalty_exp} points")
        lines.append("")
    
    if result.get("opentext_required"):
        lines.append("- **OpenText Products**: No documented OpenText experience (hard requirement)")
        lines.append("  - Experience penalty: -70 points (near-disqualifying)")
        lines.append("")
    
    # Check for low competencies in role requirements
    role_profile = engine.ROLE_PROFILES.get(rid, {})
    primary_keys = role_profile.get("primary_competencies", [])
    weak_primaries = [k for k in primary_keys if candidate["competencies"].get(k, 0) < 50]
    
    if weak_primaries:
        lines.append("- **Weak Primary Competencies**:")
        for k in weak_primaries[:3]:
            comp_display = k.replace("_", " ").title()
            score_val = candidate["competencies"].get(k, 0)
            lines.append(f"  - {comp_display}: {score_val}/100 (below threshold)")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # Risk Assessment
    lines.append("## Risk Assessment")
    lines.append("")
    
    # SAP Risk
    if not has_sap and sap_depth != "none":
        lines.append("### SAP Knowledge Gap")
        lines.append("")
        if sap_depth == "context":
            lines.append("- **Risk Level**: MODERATE")
            lines.append("- **Impact**: Candidate will need 2-3 months to understand SAP ecosystem context")
            lines.append("- **Mitigation**: Pair with SAP-experienced team member, provide SAP overview training")
        elif sap_depth == "functional":
            lines.append("- **Risk Level**: HIGH")
            lines.append("- **Impact**: 3-6 months ramp-up for SAP functional knowledge")
            lines.append("- **Mitigation**: Formal SAP training program, extended onboarding, mentorship")
        elif sap_depth == "technical":
            lines.append("- **Risk Level**: CRITICAL")
            lines.append("- **Impact**: 6-12 months to develop SAP technical proficiency")
            lines.append("- **Mitigation**: Consider alternative roles or intensive SAP certification program")
        elif sap_depth == "core":
            lines.append("- **Risk Level**: DISQUALIFYING")
            lines.append("- **Impact**: Role requires deep SAP technical expertise (ABAP/BASIS/HANA)")
            lines.append("- **Mitigation**: Not recommended for this role")
        lines.append("")
    
    # Experience match
    min_years = result.get("min_years", 0)
    if candidate["total_it_years"] < min_years:
        lines.append("### Experience Shortfall")
        lines.append("")
        lines.append(f"- **Required**: {min_years} years")
        lines.append(f"- **Candidate**: {candidate['total_it_years']} years")
        lines.append(f"- **Gap**: {min_years - candidate['total_it_years']} years")
        lines.append("- **Mitigation**: Emphasize depth of recent experience, relevant project complexity")
        lines.append("")
    
    # Ramp-up estimate
    lines.append("### Estimated Ramp-up Time")
    lines.append("")
    if score >= 85:
        lines.append("- **Time to Productivity**: 2-4 weeks")
        lines.append("- **Rationale**: Strong alignment, minimal knowledge gaps")
    elif score >= 70:
        lines.append("- **Time to Productivity**: 1-3 months")
        lines.append("- **Rationale**: Solid foundation, some domain-specific learning required")
    else:
        lines.append("- **Time to Productivity**: 3-6+ months")
        lines.append("- **Rationale**: Significant gaps require structured training program")
    lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # Recommendation
    lines.append("## Recommendation")
    lines.append("")
    lines.append(f"### **{recommendation}**")
    lines.append("")
    
    if score >= 85:
        lines.append("**Rationale**: Candidate demonstrates strong technical fit with minimal gaps. Recommend proceeding with interview process.")
        lines.append("")
        lines.append("**Conditions**: None - candidate is ready for immediate consideration.")
    elif score >= 70:
        lines.append("**Rationale**: Candidate has solid fundamentals but requires gap mitigation. Recommend proceeding with clear onboarding plan.")
        lines.append("")
        lines.append("**Conditions**:")
        if not has_sap and sap_depth != "none":
            lines.append("- Commit to SAP training program (timeline TBD based on depth)")
        if weak_primaries:
            lines.append("- Provide mentorship for weak competency areas")
        lines.append("- Extended probation period (3-6 months) with clear milestones")
    else:
        lines.append("**Rationale**: Significant gaps make this role a poor fit. Consider alternative positions.")
        lines.append("")
        lines.append("**Alternative Action**: Review candidate for better-matched roles (see below).")
    
    lines.append("")
    
    # Alternative roles
    if alternatives:
        lines.append("### Alternative Role Recommendations")
        lines.append("")
        lines.append("| Rank | Role ID | Role Name | Score | SAP Depth |")
        lines.append("|------|---------|-----------|-------|-----------|")
        for i, alt in enumerate(alternatives, start=2):
            lines.append(f"| {i} | #{alt['role_id']} | {alt['role_name'][:40]} | {alt['total_score']:.1f} | {alt['sap_depth']} |")
        lines.append("")
    
    lines.append("---")
    lines.append("")
    
    # Footer
    lines.append("## Next Steps")
    lines.append("")
    if score >= 70:
        lines.append("1. **Technical Interview**: Validate competency scores through technical assessment")
        lines.append("2. **Reference Checks**: Confirm experience claims with previous employers")
        lines.append("3. **Gap Analysis**: Detailed review of SAP/domain-specific knowledge")
        lines.append("4. **Onboarding Plan**: Develop structured ramp-up program if proceeding")
    else:
        lines.append("1. **Alternative Roles**: Review candidate against better-matched positions")
        lines.append("2. **Skills Assessment**: Determine if training program could bridge gaps")
        lines.append("3. **Client Discussion**: Confirm if client is open to extended ramp-up")
    
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"*Report generated by SAAQ Role Matching System v1.0*")
    lines.append(f"*Candidate Profile: `Analysis/candidates/{candidate['name'].lower().replace(' ', '_')}.json`*")
    lines.append(f"*Detailed Scores: `Analysis/Final/SCORE_{candidate['name'].upper().replace(' ', '_')}.csv`*")
    
    # Write report
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    
    return output_path


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_executive_report.py <candidate_slug> [role_id|--top-role]")
        sys.exit(1)
    
    candidate_ref = sys.argv[1]
    
    # Determine role
    if len(sys.argv) > 2 and sys.argv[2] != "--top-role":
        role_id = int(sys.argv[2])
    else:
        role_id = None  # Will use top role
    
    # Load candidate
    base_dir = os.path.dirname(os.path.abspath(__file__))
    loaded = load_candidate(candidate_ref, base_dir)
    candidate = loaded["candidate"]
    
    # Override engine's global CANDIDATE
    engine.CANDIDATE = candidate
    
    # Load roles and score
    csv_in = os.path.join(os.path.dirname(base_dir), "Roles", "SAAQ_Roles_v2.csv")
    results = engine.analyze_all_roles(csv_in)
    
    # Select role
    if role_id:
        result = next((r for r in results if r["role_id"] == role_id), None)
        if not result:
            print(f"ERROR: Role {role_id} not found")
            sys.exit(1)
    else:
        result = results[0]  # Top role
    
    # Generate report
    slug = candidate["name"].upper().replace(" ", "_")
    output_dir = os.path.join(base_dir, "Final")
    output_path = os.path.join(output_dir, f"EXECUTIVE_REPORT_{slug}_ROLE_{result['role_id']}.md")
    
    generate_executive_report(candidate, result, results, output_path)
    
    print(f"[OK] Executive report generated: {output_path}")
    print(f"  Candidate: {candidate['name']}")
    print(f"  Role: #{result['role_id']} - {result['role_name']}")
    print(f"  Score: {result['total_score']:.1f}/100")


if __name__ == "__main__":
    main()

# Made with Bob
