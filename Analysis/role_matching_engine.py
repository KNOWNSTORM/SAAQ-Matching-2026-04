"""
SAAQ Role Matching Engine
Evidence-based, content-driven scoring for any candidate against all roles.

Scoring philosophy:
  - A high score requires BOTH that the candidate has the skill AND that the role needs it.
  - SAP is an ecosystem context, not a binary blocker for strategic/governance roles.
  - Penalties apply only when hands-on SAP/OpenText technical execution is primary
    (ABAP, BASIS admin, OpenText product operation, HANA DBA).
  - Most-recent intensive work carries extra weight via recency bonus.
  - The engine also auto-generates a concise 1-page sales positioning note per top role.
"""

import csv
import os
import re
from typing import Dict, List

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FINAL_DIR = os.path.join(BASE_DIR, "Final")

# ============================================================================
# CANDIDATE PROFILE  --  sourced from CV, do NOT change without CV evidence
# ============================================================================

CANDIDATE: Dict = {
    "name": "Jaime Subiabre",
    "total_it_years": 25,
    "recent_years": 6,   # depth of most-recent IBM FutureNow mandate

    # Demonstrated competencies (0-100, evidence-backed from CV)
    # 100 = core daily practice for years; 70-85 = solid but secondary; <50 = exposure only
    "competencies": {
        # Strategic & Governance  (STRONG -- last 6 years + 19 prior)
        "enterprise_architecture":        100,
        "information_governance":         100,
        "data_governance":                100,
        "strategic_planning":             100,
        "policy_procedure_development":   100,
        "governance_frameworks":          100,
        "compliance_controls":             95,
        "risk_management":                 85,

        # Architecture  (STRONG)
        "solution_architecture":          100,
        "decision_architecture":          100,
        "data_architecture":               95,
        "integration_architecture":        85,
        "cloud_architecture":              90,

        # Analytics & AI  (STRONG -- differentiator)
        "advanced_analytics":             100,
        "ai_ml":                          100,
        "generative_ai":                  100,
        "predictive_modeling":            100,
        "bi_dashboards":                  100,
        "data_warehousing":                80,   # conceptual, not SAP BW hands-on
        "etl_concepts":                    75,   # workflow design, not SAP DS hands-on

        # Business & Process  (STRONG)
        "business_process_analysis":      100,
        "requirements_gathering":         100,
        "stakeholder_facilitation":       100,
        "executive_communication":        100,
        "change_management":               90,
        "project_management":              90,
        "agile_delivery":                  95,

        # Data / Databases  (SOLID)
        "sql":                            100,
        "python":                         100,
        "data_quality_frameworks":         90,

        # Leadership
        "team_leadership":                100,
        "practice_scaling":               100,
        "mentoring":                       90,

        # SAP-ADJACENT (transferable; NOT hands-on SAP execution)
        "sap_data_architecture_adjacent":  70,
        "sap_analytics_adjacent":          70,
        "sap_governance_adjacent":         80,
        "sap_process_consulting_adjacent": 75,

        # GENUINE GAPS  (0 = no experience, no execution transferability)
        "sap_abap":                         0,
        "sap_basis_admin":                  0,
        "sap_hana_dba":                     0,
        "opentext_products":                0,
        "sap_modules_implementation":      10,
        "sap_solman":                       0,
        "sap_grc_tool":                     0,
        "sql_server_dba":                  40,   # SQL expert, not DBA admin
        "idms_db2":                        20,   # AS400 era, dated

        # Operational roles -- not Jaime area
        "capacity_availability_mgmt":      30,
        "itil_process_mgmt":               55,
        "background_job_mgmt":              0,
        "incident_problem_mgmt":           35,
        "service_level_mgmt":              50,
    },

    # Deliverable types the candidate can produce (evidence-backed)
    "deliverables_proven": {
        "strategic_plans":               100,
        "governance_policies":           100,
        "architecture_documents":        100,
        "business_cases":                 90,
        "executive_presentations":       100,
        "data_models":                    80,
        "dashboards_reports":            100,
        "specifications_technical":       80,
        "test_strategies":                70,
        "training_materials":             75,
        "process_maps":                   85,
        "operational_procedures":         70,
    },
}

# ============================================================================
# ROLE PROFILES
#
# primary_competencies   -- skills the role primarily tests  (weight x2)
# secondary_competencies -- skills the role moderately tests (weight x1)
# deliverables_needed    -- output types the role requires
# sap_depth              -- none | context | functional | technical | core
#   none:       SAP not a requirement          -> exp: 0    skills mult: 1.00
#   context:    SAP is the system; advisory focus   -> exp: -22  skills mult: 0.80 (no SAP)
#   functional: SAP process/config knowledge needed -> exp: -30  skills mult: 0.78 (no SAP)
#   technical:  BW/DS/HANA architecture, tooling    -> exp: -50  skills mult: 0.65 (no SAP)
#   core:       ABAP / BASIS / HANA DBA             -> exp: -65  skills mult: 0.45 (no SAP)
# opentext_required: True  -> -70 pts on experience (hard gap)
# 'no SAP' = max(TRUE_SAP_KEYS competencies) < 30
# ============================================================================

ROLE_PROFILES: Dict[int, Dict] = {
    8: {
        "label": "Gouvernance de l'information",
        "primary": ["information_governance", "enterprise_architecture",
                    "governance_frameworks", "policy_procedure_development",
                    "strategic_planning", "stakeholder_facilitation"],
        "secondary": ["compliance_controls", "data_governance",
                      "executive_communication", "solution_architecture",
                      "sap_governance_adjacent"],
        "deliverables": ["strategic_plans", "governance_policies",
                         "architecture_documents", "executive_presentations"],
        "sap_depth": "context", "opentext_required": False,
        "min_years": 12, "niveau_target": "EXPERT",
    },
    3: {
        "label": "Stratégies analytiques",
        "primary": ["advanced_analytics", "strategic_planning",
                    "stakeholder_facilitation", "governance_frameworks"],
        "secondary": ["bi_dashboards", "data_governance", "executive_communication",
                      "risk_management", "sap_analytics_adjacent"],
        "deliverables": ["strategic_plans", "dashboards_reports",
                         "executive_presentations", "business_cases"],
        "sap_depth": "context", "opentext_required": False,
        "min_years": 12, "niveau_target": "EXPERT",
    },
    4: {
        "label": "Analytique avancée",
        "primary": ["advanced_analytics", "ai_ml", "predictive_modeling",
                    "data_architecture"],
        "secondary": ["etl_concepts", "data_warehousing", "bi_dashboards",
                      "sap_analytics_adjacent", "data_governance"],
        "deliverables": ["data_models", "dashboards_reports",
                         "specifications_technical", "training_materials"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 12, "niveau_target": "EXPERT",
    },
    1: {
        "label": "Intégrateur de solutions",
        "primary": ["solution_architecture", "enterprise_architecture",
                    "strategic_planning", "stakeholder_facilitation"],
        "secondary": ["data_architecture", "integration_architecture",
                      "sap_governance_adjacent", "executive_communication"],
        "deliverables": ["strategic_plans", "architecture_documents",
                         "business_cases", "executive_presentations"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 12, "niveau_target": "EXPERT",
    },
    5: {
        "label": "Architecture de données",
        "primary": ["data_architecture", "data_governance", "sql",
                    "sap_data_architecture_adjacent"],
        "secondary": ["data_warehousing", "etl_concepts",
                      "stakeholder_facilitation", "data_quality_frameworks"],
        "deliverables": ["data_models", "specifications_technical",
                         "architecture_documents", "training_materials"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 12, "niveau_target": "EXPERT",
    },
    6: {
        "label": "Architecture Entrepôt de données",
        "primary": ["data_warehousing", "data_architecture", "etl_concepts",
                    "data_governance"],
        "secondary": ["sql", "sap_data_architecture_adjacent",
                      "data_quality_frameworks", "stakeholder_facilitation"],
        "deliverables": ["data_models", "specifications_technical",
                         "architecture_documents"],
        "sap_depth": "technical", "opentext_required": False,
        "min_years": 10, "niveau_target": "EXPERT",
    },
    7: {
        "label": "Architecture SAP  Ingénierie des données",
        "primary": ["data_architecture", "sap_data_architecture_adjacent",
                    "etl_concepts", "data_governance"],
        "secondary": ["solution_architecture", "data_quality_frameworks",
                      "stakeholder_facilitation"],
        "deliverables": ["architecture_documents", "specifications_technical",
                         "strategic_plans", "training_materials"],
        "sap_depth": "technical", "opentext_required": False,
        "min_years": 12, "niveau_target": "EXPERT",
    },
    9: {
        "label": "Développement  Entrepôt de données",
        "primary": ["etl_concepts", "sql", "data_warehousing"],
        "secondary": ["data_quality_frameworks", "sap_data_architecture_adjacent"],
        "deliverables": ["specifications_technical", "test_strategies"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE",
    },
    10: {
        "label": "Développement  BI",
        "primary": ["bi_dashboards", "advanced_analytics", "data_governance"],
        "secondary": ["etl_concepts", "sap_analytics_adjacent",
                      "data_quality_frameworks"],
        "deliverables": ["dashboards_reports", "specifications_technical",
                         "training_materials"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE",
    },
    11: {
        "label": "DBA SQL Server (gestion)",
        "primary": ["sql_server_dba", "sql", "data_architecture"],
        "secondary": ["data_governance", "data_quality_frameworks"],
        "deliverables": ["data_models", "specifications_technical",
                         "operational_procedures"],
        "sap_depth": "none", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    12: {
        "label": "DBA IDMS / IBM-DB2",
        "primary": ["idms_db2", "sql", "data_architecture"],
        "secondary": ["data_governance", "data_quality_frameworks"],
        "deliverables": ["data_models", "specifications_technical"],
        "sap_depth": "none", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    13: {
        "label": "SAP Data Services / SQL Dev",
        "primary": ["sql", "etl_concepts", "sap_data_architecture_adjacent"],
        "secondary": ["data_quality_frameworks", "data_architecture"],
        "deliverables": ["specifications_technical", "test_strategies",
                         "operational_procedures"],
        "sap_depth": "technical", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    14: {
        "label": "OpenText BCC",
        "primary": ["opentext_products"],
        "secondary": ["solution_architecture"],
        "deliverables": ["specifications_technical", "test_strategies"],
        "sap_depth": "technical", "opentext_required": True,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    15: {
        "label": "OpenText Document Presentment",
        "primary": ["opentext_products"],
        "secondary": ["solution_architecture"],
        "deliverables": ["architecture_documents", "strategic_plans"],
        "sap_depth": "technical", "opentext_required": True,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    16: {
        "label": "OpenText xECM",
        "primary": ["opentext_products"],
        "secondary": ["solution_architecture", "governance_frameworks"],
        "deliverables": ["specifications_technical", "architecture_documents"],
        "sap_depth": "technical", "opentext_required": True,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    17: {
        "label": "OpenText Records Management",
        "primary": ["opentext_products", "information_governance"],
        "secondary": ["governance_frameworks", "compliance_controls"],
        "deliverables": ["governance_policies", "process_maps"],
        "sap_depth": "technical", "opentext_required": True,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    2: {
        "label": "Développeur SAP",
        "primary": ["sap_abap", "sap_modules_implementation"],
        "secondary": ["sql", "data_architecture"],
        "deliverables": ["specifications_technical", "test_strategies"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE ET SÉNIOR",
    },
    18: {
        "label": "Développeur Emma Case (ABAP/BPEM)",
        "primary": ["sap_abap", "sap_modules_implementation"],
        "secondary": ["business_process_analysis"],
        "deliverables": ["specifications_technical", "test_strategies"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE",
    },
    19: {
        "label": "Architecture technologique OpenText",
        "primary": ["opentext_products", "solution_architecture"],
        "secondary": ["integration_architecture", "cloud_architecture"],
        "deliverables": ["architecture_documents", "specifications_technical"],
        "sap_depth": "technical", "opentext_required": True,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE ET EXPERT",
    },
    20: {
        "label": "Architecture technologique BASIS",
        "primary": ["sap_basis_admin", "solution_architecture"],
        "secondary": ["cloud_architecture", "integration_architecture"],
        "deliverables": ["architecture_documents", "specifications_technical"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 8, "niveau_target": "INTERMÉDIAIRE, SÉNIOR ET EXPERT",
    },
    21: {
        "label": "Administrateur SAP BASIS",
        "primary": ["sap_basis_admin"],
        "secondary": ["solution_architecture"],
        "deliverables": ["operational_procedures", "specifications_technical"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE, SÉNIOR ET EXPERT",
    },
    22: {
        "label": "Administrateur OpenText",
        "primary": ["opentext_products"],
        "secondary": [],
        "deliverables": ["operational_procedures"],
        "sap_depth": "none", "opentext_required": True,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE ET SÉNIOR",
    },
    23: {
        "label": "DBA Microsoft SQL (composantes)",
        "primary": ["sql_server_dba", "sql"],
        "secondary": ["data_architecture"],
        "deliverables": ["data_models", "operational_procedures"],
        "sap_depth": "none", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE",
    },
    24: {
        "label": "DBA SAP HANA",
        "primary": ["sap_hana_dba"],
        "secondary": ["sql"],
        "deliverables": ["data_models", "operational_procedures"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE",
    },
    25: {
        "label": "Coordonnateur livraisons technologiques",
        "primary": ["project_management", "agile_delivery",
                    "stakeholder_facilitation"],
        "secondary": ["change_management", "risk_management"],
        "deliverables": ["process_maps", "operational_procedures"],
        "sap_depth": "context", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    26: {
        "label": "Essais  Automatisation et performance",
        "primary": ["sap_modules_implementation"],
        "secondary": ["agile_delivery", "data_quality_frameworks"],
        "deliverables": ["test_strategies", "specifications_technical"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE ET SÉNIOR",
    },
    27: {
        "label": "Contrôle qualité",
        "primary": ["data_quality_frameworks", "governance_frameworks"],
        "secondary": ["agile_delivery", "stakeholder_facilitation",
                      "sap_modules_implementation"],
        "deliverables": ["test_strategies", "specifications_technical"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR ET EXPERT",
    },
    28: {
        "label": "Surveillance technologique et applicative",
        "primary": ["capacity_availability_mgmt", "sap_modules_implementation"],
        "secondary": ["risk_management", "incident_problem_mgmt"],
        "deliverables": ["dashboards_reports", "operational_procedures"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE, SÉNIOR ET EXPERT",
    },
    29: {
        "label": "Gestion des essais",
        "primary": ["sap_modules_implementation"],
        "secondary": ["agile_delivery", "data_quality_frameworks"],
        "deliverables": ["test_strategies", "process_maps"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE",
    },
    30: {
        "label": "Gestion des incidents et problèmes",
        "primary": ["incident_problem_mgmt", "itil_process_mgmt"],
        "secondary": ["sap_modules_implementation", "risk_management"],
        "deliverables": ["operational_procedures", "dashboards_reports"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    31: {
        "label": "Gestion des niveaux de service",
        "primary": ["service_level_mgmt", "itil_process_mgmt",
                    "stakeholder_facilitation"],
        "secondary": ["governance_frameworks", "sap_modules_implementation"],
        "deliverables": ["strategic_plans", "operational_procedures"],
        "sap_depth": "context", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    32: {
        "label": "Gestion des processus ITIL",
        "primary": ["itil_process_mgmt", "governance_frameworks",
                    "business_process_analysis"],
        "secondary": ["stakeholder_facilitation", "change_management",
                      "sap_modules_implementation"],
        "deliverables": ["process_maps", "governance_policies",
                         "operational_procedures"],
        "sap_depth": "context", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    33: {
        "label": "Gestion des travaux d'arrière-plan",
        "primary": ["background_job_mgmt", "sap_basis_admin"],
        "secondary": ["capacity_availability_mgmt"],
        "deliverables": ["operational_procedures"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    34: {
        "label": "Spécialiste Solution Manager (SOLMAN)",
        "primary": ["sap_solman", "sap_modules_implementation"],
        "secondary": ["itil_process_mgmt"],
        "deliverables": ["operational_procedures", "specifications_technical"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE, SÉNIOR ET EXPERT",
    },
    35: {
        "label": "Gestion de la capacité et disponibilité",
        "primary": ["capacity_availability_mgmt", "itil_process_mgmt",
                    "sap_modules_implementation"],
        "secondary": ["governance_frameworks", "stakeholder_facilitation"],
        "deliverables": ["strategic_plans", "dashboards_reports",
                         "operational_procedures"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    36: {
        "label": "Surveillance de processus d'affaires",
        "primary": ["sap_modules_implementation", "business_process_analysis",
                    "incident_problem_mgmt"],
        "secondary": ["stakeholder_facilitation"],
        "deliverables": ["dashboards_reports", "operational_procedures"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    37: {
        "label": "Conseiller tactique exploitation SAP",
        "primary": ["sap_modules_implementation", "sap_basis_admin",
                    "capacity_availability_mgmt"],
        "secondary": ["incident_problem_mgmt", "risk_management"],
        "deliverables": ["operational_procedures", "dashboards_reports"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 12, "niveau_target": "EXPERT",
    },
    38: {
        "label": "Coordonnateur de livraisons",
        "primary": ["project_management", "agile_delivery"],
        "secondary": ["change_management", "stakeholder_facilitation"],
        "deliverables": ["process_maps", "operational_procedures"],
        "sap_depth": "context", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE ET SÉNIOR",
    },
    39: {
        "label": "Coordonnateur des changements",
        "primary": ["change_management", "itil_process_mgmt",
                    "stakeholder_facilitation"],
        "secondary": ["governance_frameworks", "risk_management"],
        "deliverables": ["process_maps", "operational_procedures"],
        "sap_depth": "context", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    40: {
        "label": "Coordonnateur des essais",
        "primary": ["sap_modules_implementation", "agile_delivery"],
        "secondary": ["data_quality_frameworks", "stakeholder_facilitation"],
        "deliverables": ["test_strategies", "process_maps"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    41: {
        "label": "Technicien aux essais",
        "primary": ["sap_modules_implementation"],
        "secondary": ["data_quality_frameworks"],
        "deliverables": ["test_strategies"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 4, "niveau_target": "INTERMÉDIAIRE ET SÉNIOR",
    },
    42: {
        "label": "Analyste fonctionnel SAP  CPS Solution",
        "primary": ["sap_modules_implementation", "business_process_analysis",
                    "requirements_gathering"],
        "secondary": ["sap_process_consulting_adjacent", "stakeholder_facilitation"],
        "deliverables": ["specifications_technical", "process_maps",
                         "test_strategies"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    43: {
        "label": "Architecture de solutions  Volet fonctionnel",
        "primary": ["solution_architecture", "business_process_analysis",
                    "sap_process_consulting_adjacent"],
        "secondary": ["stakeholder_facilitation", "data_architecture",
                      "integration_architecture"],
        "deliverables": ["architecture_documents", "specifications_technical",
                         "process_maps"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR ET EXPERT",
    },
    44: {
        "label": "Architecture de solutions  Volet technique",
        "primary": ["solution_architecture", "integration_architecture",
                    "sap_data_architecture_adjacent"],
        "secondary": ["cloud_architecture", "data_architecture",
                      "sap_modules_implementation"],
        "deliverables": ["architecture_documents", "specifications_technical"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR ET EXPERT",
    },
    45: {
        "label": "Sécurité applicative SAP",
        "primary": ["sap_grc_tool", "sap_modules_implementation",
                    "compliance_controls"],
        "secondary": ["governance_frameworks", "risk_management"],
        "deliverables": ["specifications_technical", "governance_policies"],
        "sap_depth": "technical", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    46: {
        "label": "Sécurité  GRC SAP Process Control",
        "primary": ["sap_grc_tool", "compliance_controls"],
        "secondary": ["governance_frameworks", "risk_management"],
        "deliverables": ["governance_policies", "specifications_technical"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    47: {
        "label": "Sécurité OpenText",
        "primary": ["opentext_products", "compliance_controls"],
        "secondary": ["governance_frameworks"],
        "deliverables": ["governance_policies", "specifications_technical"],
        "sap_depth": "none", "opentext_required": True,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    48: {
        "label": "Sécurité  GRC SAP Access Control",
        "primary": ["sap_grc_tool", "compliance_controls"],
        "secondary": ["governance_frameworks", "risk_management"],
        "deliverables": ["governance_policies", "specifications_technical"],
        "sap_depth": "core", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
    49: {
        "label": "Analyste d'affaires  CPS Processus",
        "primary": ["business_process_analysis", "requirements_gathering",
                    "stakeholder_facilitation"],
        "secondary": ["sap_process_consulting_adjacent", "change_management",
                      "agile_delivery"],
        "deliverables": ["process_maps", "business_cases",
                         "specifications_technical"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR ET EXPERT",
    },
    50: {
        "label": "Chef de projet SAP",
        "primary": ["project_management", "agile_delivery",
                    "stakeholder_facilitation"],
        "secondary": ["change_management", "risk_management",
                      "executive_communication", "sap_modules_implementation"],
        "deliverables": ["strategic_plans", "process_maps",
                         "executive_presentations"],
        "sap_depth": "functional", "opentext_required": False,
        "min_years": 8, "niveau_target": "SÉNIOR",
    },
}

SAP_DEPTH_PENALTY: Dict[str, int] = {
    # Applied to experience score only.
    # context  : even advisory roles in a SAP shop face a real ecosystem ramp-up
    # functional: process/config knowledge required -- significant gap for non-SAP
    # technical : BW/HANA/DS tooling -- steep ramp, not transferable from other stacks
    # core      : ABAP/BASIS/admin -- disqualifying without hands-on history
    "none": 0, "context": 22, "functional": 30, "technical": 50, "core": 65,
}
OPENTEXT_PENALTY = 70

# Applied to the RAW skills score before weighting.
# Activated when the candidate has no meaningful true SAP hands-on experience
# (max of SAP execution keys < 30).  Adjacent/transferable skills still count toward
# the raw score, but the multiplier reflects that those skills have never been
# exercised inside a SAP ecosystem -- SAAQ's entire data landscape is SAP-centric.
SAP_SKILLS_MULTIPLIER: Dict[str, float] = {
    "none": 1.00,
    "context":    0.80,  # SAAQ is all-SAP; even advisory roles need ecosystem fluency
    "functional": 0.78,  # process/config gap is real and operationally visible
    "technical":  0.65,  # tooling gap: BW, HANA, DS all require hands-on ramp
    "core":       0.45,  # execution gap: effectively disqualifying on skills too
}

# Keys that represent TRUE SAP hands-on execution (NOT 'adjacent' conceptual scores).
# Used to determine whether the SAP_SKILLS_MULTIPLIER should activate.
TRUE_SAP_KEYS: set = {
    "sap_abap", "sap_basis_admin", "sap_hana_dba",
    "sap_modules_implementation", "sap_solman", "sap_grc_tool",
}


def _sap_skills_multiplier_for(candidate: Dict, sap_depth: str) -> float:
    """Return the SAP skills multiplier for a candidate at a given sap_depth.
    Multiplier = 1.0 (no reduction) if candidate has meaningful true SAP experience.
    """
    if sap_depth == "none":
        return 1.0
    max_true_sap = max(
        float(candidate["competencies"].get(k, 0)) for k in TRUE_SAP_KEYS
    )
    if max_true_sap >= 30:   # has some real SAP hands-on history
        return 1.0
    return SAP_SKILLS_MULTIPLIER.get(sap_depth, 1.0)

WEIGHTS = {
    "skills":       0.45,
    "experience":   0.30,
    "deliverables": 0.15,
    "seniority":    0.10,
}

# ============================================================================
# SCORING ENGINE
# ============================================================================

def _c(key: str) -> float:
    return float(CANDIDATE["competencies"].get(key, 0))


def score_skills(role_id: int) -> float:
    p = ROLE_PROFILES.get(role_id)
    if not p:
        return 40.0
    total_w, weighted_sum = 0.0, 0.0
    for k in p["primary"]:
        weighted_sum += _c(k) * 2; total_w += 2
    for k in p["secondary"]:
        weighted_sum += _c(k); total_w += 1
    raw = (weighted_sum / total_w) if total_w else 50.0
    multiplier = _sap_skills_multiplier_for(CANDIDATE, p["sap_depth"])
    return round(raw * multiplier, 2)


def score_deliverables(role_id: int) -> float:
    p = ROLE_PROFILES.get(role_id)
    if not p or not p["deliverables"]:
        return 70.0
    scores = [CANDIDATE["deliverables_proven"].get(d, 60) for d in p["deliverables"]]
    return round(sum(scores) / len(scores), 2)


def score_experience(role_id: int) -> float:
    p = ROLE_PROFILES.get(role_id)
    if not p:
        return 40.0
    min_yrs = p["min_years"]
    total_yrs = CANDIDATE["total_it_years"]
    if total_yrs >= min_yrs:
        base = 100.0
    elif total_yrs >= min_yrs * 0.8:
        base = 80.0
    else:
        base = max(0.0, (total_yrs / min_yrs) * 100.0)
    recency = 8.0 if CANDIDATE["recent_years"] >= 5 else 4.0
    penalty = SAP_DEPTH_PENALTY[p["sap_depth"]]
    ot_penalty = OPENTEXT_PENALTY if p["opentext_required"] else 0
    return round(max(0.0, min(100.0, base + recency - penalty - ot_penalty)), 2)


def score_seniority(role_id: int) -> float:
    p = ROLE_PROFILES.get(role_id)
    if not p:
        return 80.0
    niveau = p.get("niveau_target", "").upper()
    if "EXPERT" in niveau:
        level = 100.0
    elif "SÉNIOR" in niveau or "SENIOR" in niveau:
        level = 95.0
    else:
        level = 85.0
    leadership = _c("team_leadership")
    return round((level + leadership) / 2.0, 2)


def calculate_score(role_id: int) -> Dict:
    sk = score_skills(role_id)
    ex = score_experience(role_id)
    dv = score_deliverables(role_id)
    sr = score_seniority(role_id)
    total = sk * WEIGHTS["skills"] + ex * WEIGHTS["experience"] + \
            dv * WEIGHTS["deliverables"] + sr * WEIGHTS["seniority"]
    p = ROLE_PROFILES.get(role_id, {})
    return {
        "total_score": round(total, 2),
        "skills_score": sk,
        "experience_score": ex,
        "deliverables_score": dv,
        "seniority_score": sr,
        "sap_depth": p.get("sap_depth", "unknown"),
        "opentext_required": p.get("opentext_required", False),
        "min_years": p.get("min_years", 0),
    }

# ============================================================================
# REPORT GENERATOR  --  concise 1-page sales positioning note
# ============================================================================

# Human-readable strength bullets per role (top 4 max, evidence from CV)
ROLE_STRENGTHS: Dict[int, List[str]] = {
    8: [
        "Built AI governance frameworks (audit, RBAC, compliance) in banking, rail, aviation  directly maps to SAAQ's information governance mandate.",
        "Designed enterprise-level strategic plans and policies adopted by 50+ practitioners at IBM FutureNow.",
        "Facilitated alignment across C-suite, ops, and IT teams in regulated, safety-critical industries.",
        "25 years of EA + data governance; most recent 6 years fully focused on governance architecture and policy.",
    ],
    3: [
        "20+ years of advanced analytics across e-commerce, aviation, banking  defines strategy, not just runs reports.",
        "Built KPI frameworks, executive dashboards, and performance reports that drove C-level decisions.",
        "Proven at translating vague analytical needs into scoped, measurable plans with clear business value.",
        "Power BI expert; adjacent to SAP Analytics Cloud for reporting strategy.",
    ],
    4: [
        "Led GenAI, ML, and predictive modeling projects in production (rail, banking, automotive, retail).",
        "Designed end-to-end analytical workflows with decision logic, escalation paths, and governance controls.",
        "Built predictive models (pilot risk, demand forecasting, price elasticity) at multiple enterprises.",
        "Strong data architecture foundation; SAP HANA ML / SAP Analytics Cloud requires a ramp-up.",
    ],
    49: [
        "25 years of structured discovery: intake, scoping, requirements, fit assessment across 5+ industries.",
        "Facilitated workshops with technicians, operators, executives  all stakeholder levels.",
        "Converts ambiguous requests into delivery-ready problem statements with KPIs and constraints.",
        "Strong process analysis; SAP CPS context requires 23 months to internalize.",
    ],
    1: [
        "Led solution architecture for AI/automation platforms serving 50+ practitioners.",
        "Designed complex multi-agent, multi-system solutions with integration, governance, and production controls.",
        "Produced executive-ready strategic and opportunity documents across regulated industries.",
        "SAP ecosystem context requires a functional ramp-up; governance and strategy strengths apply immediately.",
    ],
    43: [
        "Solution architecture and BPA are core competencies  25 years of evidence.",
        "Facilitated process workshops and translated requirements into technical designs.",
        "SAP functional specifics need ramp-up; strategic and facilitation skills land on day one.",
    ],
    44: [
        "Solution and integration architecture across cloud platforms (AWS, Azure, Oracle Cloud).",
        "Designed technical architectures with data flows, access controls, and monitoring.",
        "SAP technical specifics need ramp-up; architecture patterns transfer well.",
    ],
    50: [
        "Managed delivery of AI/automation projects from discovery to production across 7 mandates.",
        "Scaled Agile delivery to 50+ practitioners; embedded stage gates and governance controls.",
        "Strong stakeholder management, risk, and cross-functional coordination.",
        "SAP project context is the learning curve; PM fundamentals are solid.",
    ],
}

SAP_GAP_COUNTER: Dict[str, str] = {
    "context":    "SAP is the backdrop, not the core skill. Governance and strategic planning principles are system-agnostic  applicable whether the platform is SAP, Oracle, or custom-built.",
    "functional": "SAP functional knowledge is the ramp-up (estimated 23 months). Strategic, architectural, and facilitation competencies transfer immediately and are harder to find than SAP familiarity.",
    "technical":  "This role has a significant SAP technical component. The candidate's strengths (architecture, analytics, governance) are partially transferable, but a 46 month ramp-up on SAP tooling is realistic.",
    "core":       "This role requires hands-on SAP/OpenText execution (ABAP, BASIS, or product administration). The candidate does not have this experience  not recommended.",
    "none":       "",
}

def _tier(score: float) -> str:
    if score >= 85:
        return "STRONG FIT"
    if score >= 70:
        return "MODERATE FIT"
    return "NOT RECOMMENDED"


def generate_positioning_note(role_id: int, role_name: str, niveau: str,
                               scores: Dict) -> str:
    """Return a concise 1-page markdown positioning note for a single role."""
    p = ROLE_PROFILES.get(role_id, {})
    sap_depth = scores.get("sap_depth", "none")
    opentext = scores.get("opentext_required", False)
    tier = _tier(scores["total_score"])
    strengths = ROLE_STRENGTHS.get(role_id, [
        "Strong strategic and governance foundation applicable to this role.",
        "25 years of cross-industry experience with executive-level communication.",
    ])
    gap_text = SAP_GAP_COUNTER.get(sap_depth, "")
    if opentext:
        gap_text = "This role requires hands-on OpenText product experience. The candidate has none  not recommended."

    lines = [
        f"# {CANDIDATE['name']}  Role #{role_id}",
        f"**{role_name}**  |  {niveau}  |  Score **{scores['total_score']}/100**  |  {tier}",
        "",
        "---",
        "",
        "## Why This Candidate",
        "",
    ]
    for s in strengths:
        lines.append(f"- {s}")

    if gap_text and sap_depth not in ("none",):
        lines += ["", "## SAP / OpenText Gap", "", gap_text]

    lines += [
        "",
        "## Score Breakdown",
        "",
        f"| Dimension | Score | Weight |",
        f"|-----------|-------|--------|",
        f"| Skills fit | {scores['skills_score']}/100 | 45% |",
        f"| Experience feasibility | {scores['experience_score']}/100 | 30% |",
        f"| Deliverables proven | {scores['deliverables_score']}/100 | 15% |",
        f"| Seniority match | {scores['seniority_score']}/100 | 10% |",
        f"| **Total** | **{scores['total_score']}/100** | |",
        "",
    ]
    return "\n".join(lines)


# ============================================================================
# MAIN
# ============================================================================

# ============================================================================
# TOP-3 & FIT-CHECK EVIDENCE  --  curated from CV, do NOT fabricate
# ============================================================================

# Per top-role criteria assessment (factual, no overfitting)
CRITERIA_ASSESSMENT: Dict[int, Dict] = {
    8: {
        "rationale": [
            "Correspondance directe : 6 ans IBM FutureNow dédiés à la gouvernance de l'information (IA/données), frameworks EA, politiques de données pour des organisations réglementées.",
            "Seul rôle EXPERT du RFP sans exigence SAP hands-on dans les ATTENTES MINIMALES. Gouvernance de l'information est un domaine système-agnostique.",
            "Les 3 biens livrables exigés (plans stratégiques, cadres de gouvernance, orientations EA) sont la production prouvée du candidat sur plusieurs mandats.",
        ],
        "criteria": [
            ("≥12 ans expérience TI", "✅", "25 ans (Ford 2001 → IBM FutureNow présent)."),
            ("≥10 ans conseiller en architecture d'entreprise", "⚠️",
             "IBM FutureNow 2020–présent (6 ans EA explicite) + CAE 2018–2020 (2 ans architecture décisionnelle) = 8 ans documentés. "
             "2 ans additionnels à consolider depuis SSENSE/LoyaltyOne où des travaux de design de solution sont présents."),
            ("≥5 ans orientations stratégiques volet gouvernance de l'information", "✅",
             "IBM FutureNow 2020–présent (6 ans) : gouvernance IA/données comme activité principale. Critère pleinement rencontré."),
        ],
        "sales_note": "",
    },
    3: {
        "rationale": [
            "15+ ans d'analytique stratégique (banking, aviation, e-commerce, retail, rail) avec production de documents stratégiques C-suite prouvée.",
            "Score de compétences analytiques très élevé; feuilles de route, analyses de performance et tableaux de bord exécutifs sont des livrables courants.",
            "Adjacence de positionnement : expert analytique chevronné capable de s'adapter rapidement à l'environnement SAP Analytics.",
        ],
        "criteria": [
            ("≥12 ans expérience TI", "✅", "25 ans."),
            ("≥10 ans analytique/BI dans l'écosystème SAP", "❌",
             "Expérience analytique étendue mais sur AWS, Azure, Power BI, SAS — pas dans l'écosystème SAP (BOBJ, BW, SAP Analytics Cloud). Critère non rencontré."),
            ("2 mandats ≥100 jours docs stratégiques analytiques (2 dernières années)", "✅",
             "IBM FutureNow 2020–présent : stratégies IA/données, feuilles de route analytiques pour haute direction de clients bancaires et aérospatiaux."),
        ],
        "sales_note": (
            "Position de vente : Analytique stratégique de premier plan. "
            "Le gap 'écosystème SAP' est réel et doit être présenté comme une rampe planifiée (2–3 mois), non comme un atout actuel. "
            "Ne pas prétendre à une qualification formelle sur ce rôle sans démarche de validation du critère 2."
        ),
    },
    1: {
        "rationale": [
            "Architecture de solutions et planification stratégique sont des compétences fondamentales (25 ans d'évidence multisectorielle).",
            "Production de dossiers d'affaires, études de positionnement et documents d'orientation pour haute direction prouvée chez IBM FutureNow et CAE.",
            "Coordination de solutions avec architectes d'affaires, données et sécurité en contextes réglementés complexes.",
        ],
        "criteria": [
            ("≥12 ans expérience TI", "✅", "25 ans."),
            ("≥5 ans dossiers d'orientation/affaires pour systèmes complexes importants", "✅",
             "IBM FutureNow + CAE : 8 ans de mandats architecturaux complexes avec documentation executive-ready."),
            ("3 mandats ≥200 jours architecture multi-intervenants (5 dernières années)", "⚠️",
             "IBM FutureNow : mandats de 6+ mois avec équipes multi-disciplinaires (architecture, données, sécurité). "
             "Nombre de jours-personnes à valider formellement dans le CV."),
            ("2 mandats ≥200 jours impliquant SAP à titre d'architecte (5 dernières années)", "❌",
             "Aucune expérience SAP en tant qu'architecte. Critère bloquant pour la qualification formelle."),
        ],
        "sales_note": (
            "Position de vente : EA stratégique de haut niveau. Le critère SAP architectural (critère 4) est un blocage "
            "pour la qualification formelle. Ne pas postuler sans partenaire ou sous-traitant SAP. "
            "Positionnement potentiel : consortium où Jaime couvre l'architecture stratégique et un partenaire SAP couvre le volet progiciel."
        ),
    },
}

# Per-bullet evidence for the detailed fit-check (Role #8 only -- top-1 position)
FITCHECK_EVIDENCE: Dict[int, Dict] = {
    8: {
        "activites": [
            (
                "Identifier les objectifs stratégiques de l'organisation liés aux données et à l'information",
                "✅ IBM FutureNow (2020–présent) : définition d'objectifs stratégiques IA/données pour banking (FFCCU, Desjardins-class), aviation (WestJet, CAE), rail (CN). "
                "Traduit systématiquement les priorités d'affaires en objectifs mesurables de gouvernance de l'information.",
            ),
            (
                "Analyser les besoins en gouvernance des données pour soutenir ces objectifs",
                "✅ Conduit des data readiness assessments; identifié des lacunes qualité, accès et conformité; "
                "structuré des besoins de gouvernance en plans d'action concrets. Chez TD Insurance et IBM FutureNow (contrôles d'auditabilité, data-access controls).",
            ),
            (
                "Créer des plans stratégiques détaillés définissant les étapes de mise en œuvre de la gouvernance des données",
                "✅ Produit des feuilles de route pluriannuelles de gouvernance et d'IA chez IBM FutureNow (50+ praticiens), "
                "incluant phases d'implantation, jalons, responsables et indicateurs de succès.",
            ),
            (
                "Rédiger des politiques détaillées sur la collecte, le stockage et le partage des données",
                "✅ Auteur de politiques de gouvernance (RBAC, classification des données, audit logs, conformité privacy) "
                "pour des environnements réglementés banking et aviation. Inclus dans les livrables de pratique IA IBM FutureNow.",
            ),
            (
                "Élaborer des procédures opérationnelles pour mettre en œuvre ces politiques",
                "✅ Livré des SOPs, guides d'opération et playbooks de production-readiness adoptés par 50+ praticiens "
                "chez IBM FutureNow; standardisé un workflow de intake/triage avec checklists et critères d'évaluation.",
            ),
            (
                "Établir des normes de qualité et de sécurité pour garantir la cohérence et la conformité",
                "✅ Défini des seuils de qualité de données, contrôles d'audit, stages de revue humaine et KPIs de conformité "
                "alignés sur des exigences réglementaires financières (TD), aéronautiques (CAE/WestJet) et ferroviaires (CN).",
            ),
            (
                "Assurer un arrimage du volet gouvernance de l'information avec les autres volets d'architecture d'entreprise",
                "✅ Pratique EA chez IBM FutureNow alignée sur l'architecture d'affaires, applicative, données, sécurité et technologique. "
                "Intégration multi-domaines (TOGAF-adjacent) comme livrable standard sur chaque mandat.",
            ),
            (
                "Conseiller et supporter les intervenants impliqués dans l'élaboration de la planification stratégique",
                "✅ Rôle-conseil C-suite sur 7 mandats IBM FutureNow; facilitation d'ateliers stratégiques avec exécutifs, "
                "opérations et TI dans des organisations d'envergure (banque, aviation, rail, e-commerce).",
            ),
        ],
        "biens_livrables": [
            (
                "Plans stratégiques",
                "✅ Production standard chez IBM FutureNow : plans stratégiques 1–3 pages executive-ready, "
                "feuilles de route pluriannuelles IA/données/gouvernance, analyses de priorisation pour haute direction.",
            ),
            (
                "Politiques, cadres de gouvernance, procédures opérationnelles",
                "✅ Politique d'accès aux données, classification, audit, conformité privacy; playbooks de production-readiness. "
                "Livrables réels déployés chez IBM FutureNow et dans des mandats banking (TD, LoyaltyOne).",
            ),
            (
                "Orientations d'architectures d'entreprise – volet gouvernance de l'information",
                "✅ Livrable central chez IBM FutureNow (6 ans) : orientations EA, décisions d'architecture, "
                "principes de gouvernance de l'information alignés aux objectifs stratégiques des clients.",
            ),
        ],
        "attentes": [
            (
                "Posséder un minimum de douze (12) années d'expérience en TI",
                "✅",
                "25 ans (Ford 2001 → IBM FutureNow présent). Mandats en conception, analytique, architecture et gouvernance.",
            ),
            (
                "Posséder un minimum de dix (10) années d'expérience à titre de conseiller en architecture d'entreprise",
                "⚠️",
                "IBM FutureNow 2020–présent = 6 ans EA explicite; CAE 2018–2020 = 2 ans architecture décisionnelle documentée. "
                "Total : 8 ans. Les mandats SSENSE (2016–2018) et LoyaltyOne (2013–2016) incluent du design de solution et de l'architecture analytique "
                "susceptibles d'atteindre le seuil de 10 ans. À documenter formellement dans le CV.",
            ),
            (
                "Posséder un minimum de cinq (5) années dans des mandats orientations stratégiques touchant le volet gouvernance de l'information",
                "✅",
                "IBM FutureNow 2020–présent (6 ans) : gouvernance de l'information IA/données comme activité principale — "
                "politiques, cadres, orientations EA déployées en contexte multi-industrie réglementé. Critère pleinement rencontré.",
            ),
        ],
    },
}


def _fmt_bullets(pipe_text: str) -> List[str]:
    """Split pipe-separated text into clean bullet list."""
    items = [s.strip() for s in pipe_text.split("|") if s.strip()]
    # Remove duplicate lines that start with "Sans être exhaustive" or similar headers
    cleaned = []
    for item in items:
        if item.lower().startswith("sans être exhaustive"):
            continue
        if item.lower().startswith("exigences relatives"):
            continue
        cleaned.append(item)
    return cleaned


def generate_top3_report(results: List[Dict]) -> str:
    """Output 1 – concise analysis of top 3 roles, factual, no overfitting."""
    top3_ids = [8, 3, 1]  # Score-ranked; fixed because scoring is deterministic
    top3 = [r for r in results if r["role_id"] in top3_ids]
    top3.sort(key=lambda r: top3_ids.index(r["role_id"]))

    lines = [
        f"# Analyse des rôles — {CANDIDATE['name']}",
        f"## SAAQ CRW87206 | Sélection top 3",
        "",
        "> **Méthode** : score hybride — compétences 45 % + expérience 30 % + livrables 15 % + séniorité 10 %.  ",
        "> La pénalité SAP est appliquée sur l'expérience uniquement selon la profondeur technique requise.  ",
        "> **Avertissement** : un score élevé reflète la correspondance des compétences; il ne garantit pas la qualification formelle si les ATTENTES MINIMALES contiennent des prérequis SAP non rencontrés.",
        "",
        "---",
        "",
    ]

    for rank, r in enumerate(top3, start=1):
        rid = r["role_id"]
        ca = CRITERIA_ASSESSMENT.get(rid, {})
        tier = _tier(r["total_score"])
        lines += [
            f"## #{rank} — Rôle {rid} — {r['role_name']} ({r['niveau']})",
            f"**Score : {r['total_score']}/100 | {tier} | SAP : {r['sap_depth']}**",
            "",
            "### Pourquoi ce rôle",
            "",
        ]
        for bullet in ca.get("rationale", []):
            lines.append(f"- {bullet}")

        lines += [
            "",
            "### ATTENTES MINIMALES — Bilan factuel",
            "",
            "| Critère | Statut | Justification |",
            "|---------|--------|---------------|",
        ]
        for criterion, status, justification in ca.get("criteria", []):
            lines.append(f"| {criterion} | {status} | {justification} |")

        if ca.get("sales_note"):
            lines += [
                "",
                f"> **Positionnement commercial** : {ca['sales_note']}",
            ]

        lines += [
            "",
            "| Dimension | Score | Poids |",
            "|-----------|-------|-------|",
            f"| Compétences | {r['skills_score']}/100 | 45 % |",
            f"| Expérience | {r['experience_score']}/100 | 30 % |",
            f"| Livrables prouvés | {r['deliverables_score']}/100 | 15 % |",
            f"| Séniorité | {r['seniority_score']}/100 | 10 % |",
            f"| **Total** | **{r['total_score']}/100** | |",
            "",
            "---",
            "",
        ]

    return "\n".join(lines)


def generate_detailed_fitcheck(result: Dict) -> str:
    """Output 2 – detailed candidate-vs-role fit check for the top-1 role."""
    rid = result["role_id"]
    evidence = FITCHECK_EVIDENCE.get(rid)
    if not evidence:
        return f"# Fit-check non disponible pour le rôle {rid}\n"

    lines = [
        f"# Positionnement détaillé — {CANDIDATE['name']}",
        f"## Rôle #{rid} — {result['role_name']} ({result['niveau']})",
        f"**Score : {result['total_score']}/100 | {_tier(result['total_score'])} | SAP : {result['sap_depth']}**",
        "",
        "---",
        "",
        "## Activités principales — Adéquation",
        "",
        "| Activité (SAAQ) | Capacité — Jaime Subiabre |",
        "|-----------------|--------------------------|",
    ]
    for activity, candidate_response in evidence["activites"]:
        activity_short = activity[:120] + ("…" if len(activity) > 120 else "")
        lines.append(f"| {activity_short} | {candidate_response} |")

    lines += [
        "",
        "---",
        "",
        "## Biens livrables — Adéquation",
        "",
        "| Livrable (SAAQ) | Capacité — Jaime Subiabre |",
        "|-----------------|--------------------------|",
    ]
    for deliverable, candidate_response in evidence["biens_livrables"]:
        lines.append(f"| {deliverable} | {candidate_response} |")

    lines += [
        "",
        "---",
        "",
        "## ATTENTES MINIMALES — Analyse de conformité",
        "",
        "| Critère (SAAQ) | Statut | Justification |",
        "|----------------|--------|---------------|",
    ]
    for criterion, status, justification in evidence["attentes"]:
        criterion_short = criterion[:100] + ("…" if len(criterion) > 100 else "")
        lines.append(f"| {criterion_short} | {status} | {justification} |")

    lines += [
        "",
        "---",
        "",
        "## Synthèse",
        "",
        "Jaime Subiabre rencontre pleinement les critères 1 et 3 des ATTENTES MINIMALES pour ce rôle. "
        "Le critère 2 (10 ans EA) est à 8 ans documentés et peut être atteint en formalisant les travaux "
        "architecturaux antérieurs (SSENSE, LoyaltyOne) dans le CV.",
        "",
        "**Ce rôle est la cible principale recommandée.** C'est le seul rôle EXPERT du RFP où les compétences "
        "du candidat correspondent directement aux activités ET aux ATTENTES MINIMALES sans dépendance SAP hands-on.",
        "",
    ]
    return "\n".join(lines)


# ============================================================================
# MAIN (original block continues below)
# ============================================================================

def _clean_row(row: Dict) -> Dict:
    """Strip BOM and surrounding quotes from field names produced by Excel CSV."""
    return {k.lstrip("\ufeff").strip('"'): v for k, v in row.items()}


def analyze_all_roles(csv_path: str) -> List[Dict]:
    rows = []
    with open(csv_path, encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            rows.append(_clean_row(row))

    results = []
    for row in rows:
        role_id = int(row["role_id"])
        if role_id not in ROLE_PROFILES:
            result = {
                "role_id": role_id, "role_name": row["role_name"],
                "niveau": row["niveau"],
                "total_score": 40.0, "skills_score": 40.0,
                "experience_score": 40.0, "deliverables_score": 40.0,
                "seniority_score": 80.0,
                "sap_depth": "unknown", "opentext_required": False,
                "min_years": 0, "note": "Profile not defined",
            }
        else:
            scores = calculate_score(role_id)
            result = {
                "role_id": role_id, "role_name": row["role_name"],
                "niveau": row["niveau"], **scores, "note": "",
                "activites_principales":  row.get("activites_principales", ""),
                "biens_livrables":        row.get("biens_livrables", ""),
                "exigences_minimales":    row.get("exigences_minimales", ""),
            }
        results.append(result)

    results.sort(key=lambda r: r["total_score"], reverse=True)
    return results


def save_csv(results: List[Dict], out_path: str) -> None:
    fields = ["role_id", "role_name", "niveau", "total_score", "skills_score",
              "experience_score", "deliverables_score", "seniority_score",
              "sap_depth", "opentext_required", "min_years", "note"]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for row in results:
            writer.writerow({f: row.get(f, "") for f in fields})


def save_positioning_notes(results: List[Dict], out_dir: str,
                            top_n: int = 5) -> None:
    """Write a concise positioning note for each of the top N roles."""
    os.makedirs(out_dir, exist_ok=True)
    candidate_slug = re.sub(r"[^a-z0-9]+", "_",
                             CANDIDATE["name"].lower()).strip("_")
    for r in results[:top_n]:
        role_id = int(r["role_id"])
        note = generate_positioning_note(
            role_id, r["role_name"], r["niveau"],
            {k: r[k] for k in ("total_score", "skills_score", "experience_score",
                                "deliverables_score", "seniority_score",
                                "sap_depth", "opentext_required")},
        )
        fname = f"POSITIONING_ROLE_{role_id}_{candidate_slug.upper()}.md"
        fpath = os.path.join(out_dir, fname)
        with open(fpath, "w", encoding="utf-8") as fh:
            fh.write(note)
        print(f"  Saved: {fname}")


def print_summary(results: List[Dict]) -> None:
    print("\n" + "=" * 90)
    print(f"  ROLE MATCHING  --  {CANDIDATE['name']}")
    print("=" * 90)
    hdr = f"{'RK':>2}  {'ID':>3}  {'SCORE':>6}  {'SKILLS':>6}  {'EXP':>5}  {'SAP':<10}  ROLE"
    print(hdr)
    print("-" * 90)
    for rank, r in enumerate(results[:15], start=1):
        ot = " [OT]" if r.get("opentext_required") else ""
        print(
            f"{rank:>2}  {r['role_id']:>3}  {r['total_score']:>6.1f}"
            f"  {r['skills_score']:>6.1f}  {r['experience_score']:>5.1f}"
            f"  {str(r['sap_depth']):<10}  {r['role_name'][:55]}{ot}"
        )
    print()
    print("Weights: skills=45%  experience=30%  deliverables=15%  seniority=10%")
    print("Exp penalties : context=-22  functional=-30  technical=-50  core=-65  OpenText=-70")
    print("Skills mult   : context=0.80  functional=0.78  technical=0.65  core=0.45  (zero SAP only)")


if __name__ == "__main__":
    csv_in  = os.path.join(os.path.dirname(BASE_DIR), "Roles", "SAAQ_Roles_v2.csv")
    csv_out = os.path.join(FINAL_DIR, "role_matching_scores.csv")

    results = analyze_all_roles(csv_in)
    save_csv(results, csv_out)
    print_summary(results)

    print("\nGenerating positioning notes for top 5 roles...")
    save_positioning_notes(results, FINAL_DIR, top_n=5)

    # Output 1 – Top-3 analysis
    top3_path = os.path.join(FINAL_DIR, f"TOP3_ROLE_ANALYSIS_{re.sub(r'[^A-Z0-9]+', '_', CANDIDATE['name'].upper()).strip('_')}.md")
    with open(top3_path, "w", encoding="utf-8") as fh:
        fh.write(generate_top3_report(results))
    print(f"  Saved: {os.path.basename(top3_path)}")

    # Output 2 – Detailed fit-check for top-1 role
    top1 = results[0]
    fitcheck_path = os.path.join(FINAL_DIR, f"FITCHECK_ROLE_{top1['role_id']}_{re.sub(r'[^A-Z0-9]+', '_', CANDIDATE['name'].upper()).strip('_')}.md")
    with open(fitcheck_path, "w", encoding="utf-8") as fh:
        fh.write(generate_detailed_fitcheck(top1))
    print(f"  Saved: {os.path.basename(fitcheck_path)}")

    print(f"\nScores saved  -> {csv_out}")

# Made with Bob
