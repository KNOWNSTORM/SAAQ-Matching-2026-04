"""
Person-Days Verification Tool for SAAQ Role Matching

PURPOSE:
--------
Verify candidates meet RFP requirement: "200 person-days in last X years"
Extract from CV Markdown, calculate person-days, validate against threshold.

USAGE:
------
python Analysis/verify_person_days.py <candidate_slug> <role_id>

Example:
python Analysis/verify_person_days.py amani 23

OUTPUT:
-------
Verification report showing:
- Total person-days calculated
- Threshold requirement
- Pass/Fail status
- Project breakdown
"""

import sys
import os
import re
from datetime import datetime
from typing import Dict, List, Tuple
from pathlib import Path

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Role-specific person-days requirements (from SAAQ RFP)
ROLE_REQUIREMENTS = {
    23: {"threshold": 200, "window_years": 4, "description": "SQL Server DBA activities"},
    11: {"threshold": 200, "window_years": 5, "description": "SQL Server DBA activities"},
    2: {"threshold": 200, "window_years": 3, "description": "SAP development (INTERMÉDIAIRE)"},
    # Add more roles as needed
}


def parse_project_table(md_content: str) -> List[Dict]:
    """
    Extract project data from CV Markdown tables.
    
    Returns list of projects with:
    - client: str
    - project: str
    - function: str
    - person_days: int (Envergure j-p.)
    - year_range: str
    - months: int (Effort mois)
    """
    projects = []
    
    # Find project summary table
    table_pattern = r'\| No \| Client \| Projet \| Fonction \| Envergure \(j-p\.\) \| Année \| Effort \(mois\) \|.*?\n\| --- \|.*?\n((?:\|.*?\n)+)'
    
    matches = re.finditer(table_pattern, md_content, re.DOTALL)
    
    for match in matches:
        table_rows = match.group(1).strip().split('\n')
        
        for row in table_rows:
            if not row.strip() or row.count('|') < 7:
                continue
                
            parts = [p.strip() for p in row.split('|')]
            if len(parts) < 8:
                continue
            
            try:
                # parts[0] is empty, parts[1] is No, parts[2] is Client, etc.
                project = {
                    "no": parts[1],
                    "client": parts[2],
                    "project": parts[3],
                    "function": parts[4],
                    "person_days": int(parts[5].replace(',', '').replace(' ', '')) if parts[5].strip() else 0,
                    "year_range": parts[6],
                    "months": int(parts[7]) if parts[7].strip() else 0
                }
                projects.append(project)
            except (ValueError, IndexError) as e:
                # Skip malformed rows
                continue
    
    return projects


def calculate_years_ago(year_range: str) -> Tuple[int, int]:
    """
    Calculate how many years ago a project occurred.
    
    Args:
        year_range: "2020 - 2022" or "2024 - 2025"
    
    Returns:
        (start_years_ago, end_years_ago)
    """
    current_year = datetime.now().year
    
    # Extract years from range
    years = re.findall(r'\d{4}', year_range)
    if len(years) < 2:
        return (999, 999)  # Invalid, exclude
    
    start_year = int(years[0])
    end_year = int(years[1])
    
    start_years_ago = current_year - end_year  # Most recent point
    end_years_ago = current_year - start_year  # Oldest point
    
    return (start_years_ago, end_years_ago)


def filter_projects_by_window(projects: List[Dict], window_years: int) -> List[Dict]:
    """
    Filter projects that fall within the time window.
    
    A project is included if ANY part of it falls within the window.
    """
    filtered = []
    
    for project in projects:
        start_years_ago, end_years_ago = calculate_years_ago(project["year_range"])
        
        # Include if project overlaps with window
        # Project is relevant if it started within window OR is still ongoing within window
        if start_years_ago < window_years:
            filtered.append(project)
    
    return filtered


def calculate_person_days_for_role(projects: List[Dict], role_id: int) -> Dict:
    """
    Calculate person-days relevant to specific role.
    
    For now, uses simple heuristic based on function keywords.
    Future: Use competency mapping from role profiles.
    """
    role_req = ROLE_REQUIREMENTS.get(role_id, {})
    description = role_req.get("description", "")
    
    # Role-specific keyword matching
    role_keywords = {
        23: ["SQL Server", "DBA", "database", "données", "SQL"],
        11: ["SQL Server", "DBA", "database", "données", "SQL"],
        2: ["SAP", "développement", "ABAP", "development"],
    }
    
    keywords = role_keywords.get(role_id, [])
    
    relevant_projects = []
    total_person_days = 0
    
    for project in projects:
        # Check if project function matches role keywords
        function_lower = project["function"].lower()
        project_lower = project["project"].lower()
        
        is_relevant = any(kw.lower() in function_lower or kw.lower() in project_lower 
                         for kw in keywords)
        
        if is_relevant:
            relevant_projects.append(project)
            total_person_days += project["person_days"]
    
    return {
        "total_person_days": total_person_days,
        "relevant_projects": relevant_projects,
        "project_count": len(relevant_projects)
    }


def verify_candidate_for_role(candidate_slug: str, role_id: int) -> Dict:
    """
    Main verification function.
    
    Returns:
        {
            "candidate": str,
            "role_id": int,
            "threshold": int,
            "window_years": int,
            "calculated_person_days": int,
            "meets_requirement": bool,
            "gap": int,
            "relevant_projects": List[Dict],
            "all_projects_in_window": List[Dict]
        }
    """
    # Load CV Markdown
    md_path = os.path.join(BASE_DIR, "candidates", f"CV_{candidate_slug.title()}_*.md")
    md_files = list(Path(BASE_DIR, "candidates").glob(f"CV_*{candidate_slug.title()}*.md"))
    
    if not md_files:
        # Try lowercase
        md_files = list(Path(BASE_DIR, "candidates").glob(f"CV_*{candidate_slug.lower()}*.md"))
    
    if not md_files:
        raise FileNotFoundError(f"No CV Markdown found for candidate: {candidate_slug}")
    
    md_path = md_files[0]
    
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Parse projects
    all_projects = parse_project_table(md_content)
    
    # Get role requirements
    role_req = ROLE_REQUIREMENTS.get(role_id)
    if not role_req:
        raise ValueError(f"Role {role_id} not configured in ROLE_REQUIREMENTS")
    
    threshold = role_req["threshold"]
    window_years = role_req["window_years"]
    
    # Filter by time window
    projects_in_window = filter_projects_by_window(all_projects, window_years)
    
    # Calculate person-days for role
    calculation = calculate_person_days_for_role(projects_in_window, role_id)
    
    total_person_days = calculation["total_person_days"]
    meets_requirement = total_person_days >= threshold
    gap = max(0, threshold - total_person_days)
    
    return {
        "candidate": candidate_slug,
        "role_id": role_id,
        "role_description": role_req["description"],
        "threshold": threshold,
        "window_years": window_years,
        "calculated_person_days": total_person_days,
        "meets_requirement": meets_requirement,
        "gap": gap,
        "relevant_projects": calculation["relevant_projects"],
        "all_projects_in_window": projects_in_window,
        "total_projects_parsed": len(all_projects)
    }


def print_verification_report(result: Dict):
    """
    Print human-readable verification report.
    """
    print("\n" + "="*80)
    print(f"  PERSON-DAYS VERIFICATION REPORT")
    print("="*80)
    print(f"Candidate: {result['candidate'].upper()}")
    print(f"Role: #{result['role_id']} - {result['role_description']}")
    print(f"Requirement: {result['threshold']} person-days in last {result['window_years']} years")
    print("-"*80)
    
    print(f"\nCalculated Person-Days: {result['calculated_person_days']}")
    print(f"Threshold: {result['threshold']}")
    print(f"Status: {'[PASS]' if result['meets_requirement'] else '[FAIL]'}")
    
    if not result['meets_requirement']:
        print(f"Gap: {result['gap']} person-days short")
    
    print(f"\nRelevant Projects ({len(result['relevant_projects'])}):")
    print("-"*80)
    
    for proj in result['relevant_projects']:
        print(f"  • {proj['client']} ({proj['year_range']})")
        print(f"    Function: {proj['function']}")
        print(f"    Person-Days: {proj['person_days']} | Months: {proj['months']}")
        print()
    
    print(f"All Projects in Window ({len(result['all_projects_in_window'])}):")
    print("-"*80)
    for proj in result['all_projects_in_window']:
        print(f"  • {proj['client']} - {proj['function']} ({proj['year_range']}): {proj['person_days']} j-p")
    
    print(f"\nTotal Projects Parsed: {result['total_projects_parsed']}")
    print("="*80 + "\n")


def main():
    """
    CLI entry point
    """
    if len(sys.argv) != 3:
        print("Usage: python verify_person_days.py <candidate_slug> <role_id>")
        print("\nExample:")
        print("  python Analysis/verify_person_days.py amani 23")
        sys.exit(1)
    
    candidate_slug = sys.argv[1]
    role_id = int(sys.argv[2])
    
    try:
        result = verify_candidate_for_role(candidate_slug, role_id)
        print_verification_report(result)
        
        # Exit code: 0 if pass, 1 if fail
        sys.exit(0 if result['meets_requirement'] else 1)
        
    except FileNotFoundError as e:
        print(f"[ERROR] {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"[ERROR] {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] Verification failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

# Made with Bob
