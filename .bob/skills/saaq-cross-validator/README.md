# SAAQ Cross-Validator Skill

**Version**: 1.0.1  
**Status**: Architecture Flawed - Use for Error Detection Only

---

## Purpose

Validate candidate scoring consistency through blind re-analysis and delta reporting.

**What It Measures**: Scoring consistency (agreement between assessments)  
**What It Does NOT Measure**: Scoring accuracy or true inter-rater reliability

---

## Critical Limitation (v1.0.0)

**Context contamination in single-session workflow.** Re-scorer sees original scores before re-scoring, causing anchoring bias.

**Test Evidence** (Sasan, 2026-04-17):
- 79.3% exact matches (suspiciously high)
- 100% agreement within ±15 points
- Mean delta: +0.86 points (near-zero suggests anchoring)
- Max variance: ±5 points (too tight for independent scorers)

**Root Cause**: Cannot instruct LLM to "forget" information in context window.

**Status**: Measures consistency, NOT reliability. Use only for error detection.

---

## What This System CAN Do

✅ Detect gross inconsistencies (>15 point variance)  
✅ Identify systematic scoring patterns (inflation/deflation)  
✅ Support scorer calibration  
✅ Generate audit trail

## What This System CANNOT Do

❌ Prove scores are accurate (no ground truth validation)  
❌ Eliminate scorer bias (same LLM = same biases)  
❌ Predict job performance  
❌ Replace human judgment  
❌ Guarantee true independence (v1.0.0 flaw)

---

## Known Issues

| Issue | Severity | Status | Fix Version |
|-------|----------|--------|-------------|
| Context contamination in single-session | CRITICAL | Confirmed | v1.1.0 |
| No ground truth validation | HIGH | Inherent | v2.0.0 |
| Arbitrary 75% agreement threshold | MEDIUM | Untested | v1.2.0 |
| Same LLM bias across scorers | MEDIUM | Architectural | Future |

---

## Solution Design (v1.1.0)

**Dual-Session Architecture** using `new_task` tool:

```
Session 1: Original scoring → Save to candidate.json
[ISOLATION BOUNDARY]
Session 2: Blind re-scoring (CV only) → Save to candidate_reanalysis.json
[ISOLATION BOUNDARY]
Session 3: Delta calculation → Generate report
```

**Key Features**:
- True blindness (Session 2 never sees Session 1 outputs)
- Verifiable (file timestamps prove scoring order)
- Auditable (independent artifacts per session)
- Fail-safe (abort if Session 2 tries to read original JSON)

---

## ARAA Analysis Summary

**Claim**: Cross-validator establishes scoring reliability through blind re-analysis.

**Blind Spot**: Assumes LLM re-analysis is independent when it may reproduce same biases. Agreement rate threshold (75%) is arbitrary.

**Counter-Force**: Agreement between two biased scorers proves nothing. Need ground truth (hiring outcomes) or third independent scorer.

**Stress Test**: Both scorers consistently overvalue "strategic planning" due to buzzwords. Agreement: 95%. Result: Candidate fails in role. System validates bias instead of detecting it.

**Severity**: High — False confidence in unreliable scores leads to bad hiring decisions.

**Synthesis**: Cross-validator measures consistency, not validity. Useful for detecting gross errors and calibrating scorers, but cannot prove scores predict job performance.

---

## Quick Start

```bash
# Activate skill
use_skill saaq-cross-validator

# Follow workflow in SKILL.md
```

**DO NOT USE v1.0.0 for reliability claims.** Use only for detecting gross scoring errors.

---

## Files

- **README.md** (this file) - Complete documentation
- **SKILL.md** - Executable workflow (FLAWED in v1.0.0)

---

## Development Status

- ✅ v1.0.0: Initial implementation (FLAWED)
- ✅ v1.0.1: Post-test analysis + documentation
- 🔄 v1.1.0: Dual-session architecture (IN PROGRESS)
- ⏳ v1.2.0: Threshold calibration
- ⏳ v2.0.0: Ground truth validation

---

## Test Results

**Sasan Raeissian** (2026-04-17):
- Agreement: 100% within ±15 points
- Exact matches: 79.3% (46/58 competencies)
- Mean delta: +0.86 points
- Max variance: ±5 points

**Conclusion**: Suspiciously high agreement confirms context contamination. System measures consistency, not reliability.

**Report**: `Analysis/Final/CROSS_VALIDATION_SASAN_RAEISSIAN.md`