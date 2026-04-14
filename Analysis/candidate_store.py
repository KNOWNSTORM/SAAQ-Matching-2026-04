import json
import os
from typing import Any, Dict, Iterable, Tuple

COMPETENCY_KEYS: Tuple[str, ...] = (
    "enterprise_architecture",
    "information_governance",
    "data_governance",
    "strategic_planning",
    "policy_procedure_development",
    "governance_frameworks",
    "compliance_controls",
    "risk_management",
    "solution_architecture",
    "decision_architecture",
    "data_architecture",
    "integration_architecture",
    "cloud_architecture",
    "advanced_analytics",
    "ai_ml",
    "generative_ai",
    "predictive_modeling",
    "bi_dashboards",
    "data_warehousing",
    "etl_concepts",
    "business_process_analysis",
    "requirements_gathering",
    "stakeholder_facilitation",
    "executive_communication",
    "change_management",
    "project_management",
    "agile_delivery",
    "sql",
    "python",
    "data_quality_frameworks",
    "team_leadership",
    "practice_scaling",
    "mentoring",
    "sap_data_architecture_adjacent",
    "sap_analytics_adjacent",
    "sap_governance_adjacent",
    "sap_process_consulting_adjacent",
    "sap_abap",
    "sap_basis_admin",
    "sap_hana_dba",
    "opentext_products",
    "sap_modules_implementation",
    "sap_solman",
    "sap_grc_tool",
    "sql_server_dba",
    "idms_db2",
    "capacity_availability_mgmt",
    "itil_process_mgmt",
    "background_job_mgmt",
    "incident_problem_mgmt",
    "service_level_mgmt",
)

DELIVERABLE_KEYS: Tuple[str, ...] = (
    "strategic_plans",
    "governance_policies",
    "architecture_documents",
    "business_cases",
    "executive_presentations",
    "data_models",
    "dashboards_reports",
    "specifications_technical",
    "test_strategies",
    "training_materials",
    "process_maps",
    "operational_procedures",
)

ALLOWED_ASSESSMENT_PREFIXES = ("✅", "⚠️", "⚠", "❌")
ALLOWED_STATUS_VALUES = {"✅", "⚠️", "⚠", "❌"}


def empty_candidate_template() -> Dict[str, Any]:
    return {
        "name": "Candidate Name",
        "total_it_years": 0,
        "recent_years": 0,
        "competencies": {key: 0 for key in COMPETENCY_KEYS},
        "deliverables_proven": {key: 0 for key in DELIVERABLE_KEYS},
        "fitcheck_evidence": {},
    }


def candidate_slug(candidate_name: str) -> str:
    safe = []
    for char in candidate_name.lower():
        safe.append(char if char.isalnum() else "_")
    slug = "".join(safe)
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug.strip("_")


def load_candidate(candidate_ref: str, base_dir: str) -> Dict[str, Any]:
    json_path = _candidate_json_path(candidate_ref, base_dir)
    if os.path.exists(json_path):
        with open(json_path, encoding="utf-8") as fh:
            payload = json.load(fh)
        normalized = normalize_candidate_payload(payload, json_path)
        normalized["source_path"] = json_path
        return normalized

    raise FileNotFoundError(
        f"Candidate file not found: {json_path}. "
        "Use Analysis/candidates/template.json as the source template."
    )


def normalize_candidate_payload(payload: Dict[str, Any], source: str) -> Dict[str, Any]:
    candidate = {
        "name": _require_text(payload.get("name"), source, "name"),
        "total_it_years": _normalize_score(payload.get("total_it_years", 0), source, "total_it_years"),
        "recent_years": _normalize_score(payload.get("recent_years", 0), source, "recent_years"),
        "competencies": _normalize_scored_map(
            payload.get("competencies", {}),
            COMPETENCY_KEYS,
            source,
            "competencies",
        ),
        "deliverables_proven": _normalize_scored_map(
            payload.get("deliverables_proven", {}),
            DELIVERABLE_KEYS,
            source,
            "deliverables_proven",
        ),
    }
    return {
        "candidate": candidate,
        "fitcheck_evidence": _normalize_fitcheck(
            payload.get("fitcheck_evidence", payload.get("FITCHECK_EVIDENCE", {})),
            source,
        ),
    }


def serializable_candidate_payload(candidate: Dict[str, Any], fitcheck_evidence: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "name": candidate["name"],
        "total_it_years": candidate["total_it_years"],
        "recent_years": candidate["recent_years"],
        "competencies": {key: candidate["competencies"].get(key, 0) for key in COMPETENCY_KEYS},
        "deliverables_proven": {key: candidate["deliverables_proven"].get(key, 0) for key in DELIVERABLE_KEYS},
        "fitcheck_evidence": {
            str(role_id): {
                "activites": list(role_evidence.get("activites", [])),
                "biens_livrables": list(role_evidence.get("biens_livrables", [])),
                "attentes": list(role_evidence.get("attentes", [])),
            }
            for role_id, role_evidence in sorted(fitcheck_evidence.items())
        },
    }


def _candidate_json_path(candidate_ref: str, base_dir: str) -> str:
    candidate_ref = candidate_ref.strip()
    if candidate_ref.endswith(".json"):
        if os.path.isabs(candidate_ref):
            return candidate_ref
        return os.path.join(base_dir, candidate_ref)

    slug = candidate_ref
    slug = os.path.splitext(os.path.basename(slug))[0]
    return os.path.join(base_dir, "candidates", f"{slug}.json")


def _normalize_fitcheck(raw_fitcheck: Any, source: str) -> Dict[int, Dict[str, Any]]:
    if raw_fitcheck is None:
        return {}
    if not isinstance(raw_fitcheck, dict):
        raise ValueError(f"{source}: fitcheck_evidence must be a dictionary")

    normalized: Dict[int, Dict[str, Any]] = {}
    for role_id, role_evidence in raw_fitcheck.items():
        if not isinstance(role_evidence, dict):
            raise ValueError(f"{source}: fitcheck for role {role_id} must be a dictionary")
        normalized[int(role_id)] = {
            "activites": _normalize_assessment_items(
                role_evidence.get("activites", []),
                source,
                role_id,
                "activites",
            ),
            "biens_livrables": _normalize_assessment_items(
                role_evidence.get("biens_livrables", []),
                source,
                role_id,
                "biens_livrables",
            ),
            "attentes": _normalize_requirement_items(
                role_evidence.get("attentes", []),
                source,
                role_id,
            ),
        }
    return normalized


def _normalize_assessment_items(items: Any, source: str, role_id: Any, section: str) -> list[Dict[str, str]]:
    if not isinstance(items, list):
        raise ValueError(f"{source}: role {role_id} {section} must be a list")

    normalized = []
    for index, item in enumerate(items, start=1):
        if isinstance(item, dict):
            requirement = item.get("requirement")
            assessment = item.get("assessment")
        elif isinstance(item, (list, tuple)) and len(item) == 2:
            requirement, assessment = item
        else:
            raise ValueError(
                f"{source}: role {role_id} {section}[{index}] must be a 2-item tuple/list or a dictionary"
            )

        requirement_text = _require_text(requirement, source, f"role {role_id} {section}[{index}].requirement")
        assessment_text = _require_text(assessment, source, f"role {role_id} {section}[{index}].assessment")
        if not assessment_text.startswith(ALLOWED_ASSESSMENT_PREFIXES):
            raise ValueError(
                f"{source}: role {role_id} {section}[{index}] assessment must start with ✅, ⚠️, or ❌"
            )
        normalized.append({
            "requirement": requirement_text,
            "assessment": assessment_text,
        })
    return normalized


def _normalize_requirement_items(items: Any, source: str, role_id: Any) -> list[Dict[str, str]]:
    if not isinstance(items, list):
        raise ValueError(f"{source}: role {role_id} attentes must be a list")

    normalized = []
    for index, item in enumerate(items, start=1):
        if isinstance(item, dict):
            requirement = item.get("requirement")
            status = item.get("status")
            assessment = item.get("assessment")
        elif isinstance(item, (list, tuple)) and len(item) == 3:
            requirement, status, assessment = item
        else:
            raise ValueError(
                f"{source}: role {role_id} attentes[{index}] must be a 3-item tuple/list or a dictionary"
            )

        status_text = _require_text(status, source, f"role {role_id} attentes[{index}].status")
        if status_text not in ALLOWED_STATUS_VALUES:
            raise ValueError(
                f"{source}: role {role_id} attentes[{index}] status must be ✅, ⚠️, or ❌"
            )
        normalized.append({
            "requirement": _require_text(
                requirement,
                source,
                f"role {role_id} attentes[{index}].requirement",
            ),
            "status": "⚠️" if status_text == "⚠" else status_text,
            "assessment": _require_text(
                assessment,
                source,
                f"role {role_id} attentes[{index}].assessment",
            ),
        })
    return normalized


def _normalize_scored_map(values: Any, allowed_keys: Iterable[str], source: str, label: str) -> Dict[str, float]:
    if not isinstance(values, dict):
        raise ValueError(f"{source}: {label} must be a dictionary")

    allowed_keys = tuple(allowed_keys)
    unknown = sorted(set(values) - set(allowed_keys))
    if unknown:
        raise ValueError(f"{source}: unknown {label} keys: {', '.join(unknown)}")

    normalized = {}
    for key in allowed_keys:
        normalized[key] = _normalize_score(values.get(key, 0), source, f"{label}.{key}")
    return normalized


def _normalize_score(value: Any, source: str, label: str) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{source}: {label} must be numeric") from exc
    if score < 0 or score > 100:
        raise ValueError(f"{source}: {label} must be between 0 and 100")
    if score.is_integer():
        return int(score)
    return round(score, 2)


def _require_text(value: Any, source: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{source}: {label} must be a non-empty string")
    return value.strip()