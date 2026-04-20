#!/usr/bin/env python3
"""
Parse SAAQ role requirements from CSV to extract person-days thresholds.

This script extracts person-days requirements from the "exigences_minimales" column
of SAAQ_Roles_v2.csv and generates a JSON file with structured requirements.

Usage:
    python Analysis/parse_role_requirements.py

Output:
    Analysis/role_requirements.json - Structured role requirements
"""

import csv
import json
import re
from pathlib import Path


def parse_person_days_requirement(exigences_text):
    """
    Extract person-days threshold and time window from requirements text.
    
    Args:
        exigences_text: Text from exigences_minimales column
        
    Returns:
        dict: {"threshold": int, "window_years": int} or None if not found
    """
    if not exigences_text:
        return None
    
    # Pattern 1: "X jours-personnes au cours des Y dernières années"
    # Example: "200 jours-personnes au cours des 4 dernières années"
    # Note: Handle both "jours-personnes" and "jours -personnes" (space before hyphen)
    pattern1 = r"(\d+)\s+jours?\s*-\s*personnes?\s+au cours des\s+(\d+)\s+dernières années"
    
    # Pattern 2: "X jours-personnes dans un maximum de Y mandats"
    # Example: "480 jours-personnes dans un maximum de cinq (5) mandats"
    pattern2 = r"(\d+)\s+jours?\s*-\s*personnes?\s+dans un maximum de"
    
    # Pattern 3: "minimum de X jours-personnes"
    # Example: "un minimum de 200 jours-personnes"
    pattern3 = r"minimum de\s+(\d+)\s+jours?\s*-\s*personnes?"
    
    # Try pattern 1 first (most specific)
    match = re.search(pattern1, exigences_text, re.IGNORECASE)
    if match:
        threshold = int(match.group(1))
        window_years = int(match.group(2))
        return {"threshold": threshold, "window_years": window_years}
    
    # Try pattern 2 (has threshold but no explicit window)
    match = re.search(pattern2, exigences_text, re.IGNORECASE)
    if match:
        threshold = int(match.group(1))
        # Extract window from context (look for "au cours des X dernières années")
        window_match = re.search(r"au cours des\s+(\d+)\s+dernières années", exigences_text, re.IGNORECASE)
        window_years = int(window_match.group(1)) if window_match else 5  # Default to 5 years
        return {"threshold": threshold, "window_years": window_years}
    
    # Try pattern 3 (minimum threshold, need to find window)
    match = re.search(pattern3, exigences_text, re.IGNORECASE)
    if match:
        threshold = int(match.group(1))
        # Extract window from context
        window_match = re.search(r"au cours des\s+(\d+)\s+dernières années", exigences_text, re.IGNORECASE)
        window_years = int(window_match.group(1)) if window_match else 5  # Default to 5 years
        return {"threshold": threshold, "window_years": window_years}
    
    return None


def parse_role_requirements_csv(csv_path):
    """
    Parse SAAQ_Roles_v2.csv and extract role requirements.
    
    Args:
        csv_path: Path to SAAQ_Roles_v2.csv
        
    Returns:
        dict: Role requirements indexed by role_id
    """
    requirements = {}
    
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            role_id = int(row['role_id'])
            role_name = row['role_name']
            niveau = row['niveau']
            exigences = row['exigences_minimales']
            
            # Parse person-days requirement
            person_days_req = parse_person_days_requirement(exigences)
            
            requirements[role_id] = {
                "role_name": role_name,
                "niveau": niveau,
                "person_days": person_days_req
            }
    
    return requirements


def generate_summary_report(requirements):
    """
    Generate a summary report of parsed requirements.
    
    Args:
        requirements: Dict of role requirements
        
    Returns:
        str: Summary report text
    """
    total_roles = len(requirements)
    roles_with_person_days = sum(1 for r in requirements.values() if r["person_days"])
    roles_without_person_days = total_roles - roles_with_person_days
    
    report = []
    report.append("=" * 80)
    report.append("SAAQ Role Requirements Parsing Summary")
    report.append("=" * 80)
    report.append(f"\nTotal roles: {total_roles}")
    report.append(f"Roles with person-days requirements: {roles_with_person_days}")
    report.append(f"Roles without person-days requirements: {roles_without_person_days}")
    report.append(f"\nCoverage: {roles_with_person_days/total_roles*100:.1f}%")
    
    # Group by threshold
    threshold_groups = {}
    for role_id, req in requirements.items():
        if req["person_days"]:
            threshold = req["person_days"]["threshold"]
            if threshold not in threshold_groups:
                threshold_groups[threshold] = []
            threshold_groups[threshold].append(role_id)
    
    report.append("\n" + "=" * 80)
    report.append("Person-Days Thresholds Distribution")
    report.append("=" * 80)
    for threshold in sorted(threshold_groups.keys()):
        roles = threshold_groups[threshold]
        report.append(f"\n{threshold} person-days: {len(roles)} roles")
        report.append(f"  Role IDs: {', '.join(map(str, sorted(roles)))}")
    
    # List roles without person-days requirements
    roles_without = [role_id for role_id, req in requirements.items() if not req["person_days"]]
    if roles_without:
        report.append("\n" + "=" * 80)
        report.append("Roles Without Person-Days Requirements")
        report.append("=" * 80)
        for role_id in sorted(roles_without):
            req = requirements[role_id]
            report.append(f"\nRole #{role_id}: {req['role_name']}")
            report.append(f"  Niveau: {req['niveau']}")
    
    return "\n".join(report)


def main():
    """Main execution function."""
    # Paths
    csv_path = Path("Roles/SAAQ_Roles_v2.csv")
    output_json = Path("Analysis/role_requirements.json")
    output_report = Path("Analysis/role_requirements_summary.txt")
    
    print("Parsing SAAQ role requirements...")
    print(f"Input: {csv_path}")
    
    # Parse CSV
    requirements = parse_role_requirements_csv(csv_path)
    
    # Save JSON
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(requirements, f, indent=2, ensure_ascii=False)
    print(f"Output: {output_json}")
    
    # Generate and save summary report
    summary = generate_summary_report(requirements)
    with open(output_report, 'w', encoding='utf-8') as f:
        f.write(summary)
    print(f"Summary: {output_report}")
    
    # Print summary to console
    print("\n" + summary)
    
    print("\n[SUCCESS] Role requirements parsed successfully!")


if __name__ == "__main__":
    main()

# Made with Bob
