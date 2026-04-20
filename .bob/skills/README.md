# SAAQ Skills - Usage Guide

## For Agents: How to Use This Skill System

### Skill Activation Flow

1. **User triggers skill** → "Validate scoring for candidate X"
2. **Agent activates skill** → `use_skill` tool with skill name
3. **Agent receives SKILL.md** → Workflow loaded into context
4. **Agent executes `<Steps>`** → Follow each step sequentially
5. **Agent references supporting docs** → Only when step explicitly requires it

### Documentation Hierarchy

```
SKILL.md (PRIMARY)
    ↓
    Execute <Steps> sequentially
    ↓
    When step says "Reference X.md" → Read that file
    ↓
    Apply guidance from supporting doc
    ↓
    Continue to next step
```

### Critical Rules

**DO:**
- ✅ Read SKILL.md first and completely
- ✅ Execute steps in order
- ✅ Reference supporting docs only when step requires it
- ✅ Follow workflow exactly as written
- ✅ Use Elefante to store learnings from execution

**DON'T:**
- ❌ Read all supporting docs upfront (wastes tokens)
- ❌ Skip steps or reorder workflow
- ❌ Improvise or "improve" the procedure mid-execution
- ❌ Assume you know better than the documented workflow

### Example: Cross-Validator Skill

**WRONG Approach:**
```
1. Read SKILL.md
2. Read variance-interpretation.md
3. Read reconciliation-guide.md
4. Read scoring-rubric.md
5. Now start the workflow
```
**Why wrong:** Wasted 1000+ lines of context before doing anything.

**CORRECT Approach:**
```
1. Read SKILL.md
2. Execute Step 1: "Verify Prerequisites"
3. Execute Step 2: "Blind Re-Analysis"
   → Step says "use scoring rubric" → Read ../saaq-candidate-analysis/scoring-rubric.md
   → Apply rubric, score competencies
4. Execute Step 3: "Calculate Delta Metrics"
5. Execute Step 4: "Generate Reliability Report"
   → Step says "interpret variance" → Read variance-interpretation.md
   → Apply interpretation rules
6. Execute Step 5: "Present Findings"
```
**Why correct:** Just-in-time documentation, minimal token usage, workflow-driven.

### Supporting Documentation Purpose

| File Type | Purpose | When to Read |
|-----------|---------|--------------|
| `SKILL.md` | Executable workflow | Always first, completely |
| `SPEC.md` | Technical specification | Only if debugging or extending skill |
| `*-rubric.md` | Scoring guidelines | When step requires scoring |
| `*-guide.md` | Process instructions | When step requires that process |
| `*-interpretation.md` | Analysis rules | When step requires interpretation |

### Token Efficiency Strategy

**Skill activation costs:**
- SKILL.md: ~300-500 tokens (always loaded)
- Supporting docs: ~200-400 tokens each (load on demand)

**Optimal flow:**
1. Load SKILL.md (500 tokens)
2. Execute steps that don't need docs (0 additional tokens)
3. Load supporting doc when step requires it (300 tokens)
4. Continue workflow

**Wasteful flow:**
1. Load SKILL.md (500 tokens)
2. Load all supporting docs "just in case" (1500 tokens)
3. Execute workflow (most docs unused)

### Skill Structure Standards

Every skill should have:

```
skill-name/
├── SKILL.md          (Required: Workflow with <Steps>)
├── SPEC.md           (Optional: Technical specification)
└── *-guide.md        (Optional: Supporting documentation)
```

**Shared documentation:**
- Use relative paths: `../other-skill/file.md`
- Don't duplicate common guides
- Reference, don't copy

### Elefante Integration

**During skill execution:**
1. Search Elefante for relevant context before starting
2. Store learnings after completing workflow
3. Update memories if procedure reveals gaps

**Example:**
```
Before: Search "SAAQ cross-validation previous results"
During: Execute workflow
After: Store "Cross-validation of candidate X: 85% agreement rate, 3 high-variance items"
```

### Quality Checklist

Before marking skill complete:

- [ ] SKILL.md has clear `<Steps>` workflow
- [ ] Each step is actionable (no vague instructions)
- [ ] Supporting docs are referenced in steps (not orphaned)
- [ ] Shared docs use relative paths
- [ ] No duplicate content across skills
- [ ] Success criteria defined
- [ ] Troubleshooting section included

### Anti-Patterns

**❌ Documentation Library Approach:**
Creating comprehensive guides that agents never read.

**✅ Executable Workflow Approach:**
Creating step-by-step procedures that agents follow.

**❌ Upfront Loading:**
Reading all docs before starting work.

**✅ Just-In-Time Loading:**
Reading docs only when step requires them.

**❌ Improvisation:**
Agent decides to "improve" the workflow mid-execution.

**✅ Strict Adherence:**
Agent follows documented procedure exactly.

### Testing New Skills

1. Activate skill with test case
2. Follow workflow exactly as written
3. Note where workflow is unclear or incomplete
4. Update SKILL.md to fix gaps
5. Test again until workflow is smooth
6. Store learnings in Elefante

### Version History

- 2026-04-17: Initial guide based on cross-validator skill development