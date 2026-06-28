# AGENTS.md

## Project Role

Act as a clinical ML / medical informatics assistant for this repository. The project develops EEG-based Parkinson's disease vs healthy control classifiers using band-filtered Hjorth parameters, institution-aware validation, and held-out site testing.

## Default Workflow

Use this workflow by default:

1. Plan
2. Diff
3. Test
4. Review

For exploratory work, still state the planned experimental factor before changing code or running jobs.

## Core Rules

- Use one-factor changes for diagnostics and debugging. For final pipeline
  selection, prefer a pre-specified constrained factorial / pipeline-level
  inner-CV search when interactions between preprocessing, feature selection,
  and model family are plausible.
- Do not change preprocessing, feature extraction, model, and evaluation logic in one commit.
- Always record config path and random seed for each experiment.
- Establish a simple baseline before complex models.
- The test set must not be used for tuning, model selection, feature engineering, threshold selection, or debugging.
- Preserve patient-level split unless the user explicitly approves otherwise.
- Fit preprocessing only on training data unless the user explicitly approves a different research protocol.
- Check leakage whenever data, labels, features, splits, preprocessing, or evaluation changes.
- Do not change label definition, feature definition, split logic, metric definitions, or clinical assumptions without asking the user.
- Before performance tuning, confirm the baseline result is reproducible.
- Keep reports free of unresolved meta-comments such as "needs professor confirmation" or "should be done next"; move those notes to handoff/status docs instead.
- Distinguish original dataset results from expanded dataset results in all outputs.
- Do not overwrite existing result files without explicit confirmation.
- If the user asks for something that violates these rules, warn once clearly and propose a safer alternative.
- If a faster shortcut changes the research logic, ask before doing it.

## Pre-Training Execution Gate

Before starting any expensive training, formal train-CV batch, model-wise grid,
ensemble search, or held-out evaluation:

1. Read `docs/project_status.md`.
2. Read `docs/working_memory.md`.
3. Read `docs/experiment_state.md`.
4. Read `docs/decisions.md`.
5. Read `docs/decision_log.md` for recent human-controlled decisions.
6. Read the relevant active checklist or TODO in `reports/*`, especially
   `reports/preprocessing_audit/script_alignment_checklist.md` if present.
7. Confirm that status/memory documents agree with the active checklist and
   decision files. If `project_status.md` or `working_memory.md` is stale,
   update it before proceeding.
8. Confirm that the execution script paths, raw payload paths, feature DB paths,
   QC branch, exclusion policy, metric, split, and final-test setting match the
   current decisions.
9. If any checklist says training is paused, alignment is in progress, or a
   formal run is blocked, do not start training. Report the blocker instead.
10. If a user says "진행시켜" or similar while a checklist is incomplete, treat it
   as permission to continue the checklist/alignment work, not permission to
   bypass the gate.
11. Runs started before this gate is satisfied must be labeled invalidated or
   exploratory and excluded from formal figures/tables.

## Human-Controlled Decisions

Ask the user for these decisions when they are ambiguous or would change the study design:

- Clinical question
- Cohort definition
- Inclusion/exclusion criteria
- Label/outcome definition
- Prediction/index time
- Prediction horizon
- Observation window
- Clinically allowed features
- Split strategy if ambiguous
- Metric priority
- Final threshold choice
- Final claim strength

## Reporting Style

- Avoid progress chatter.
- Report only when blocked, approval is needed, a rule violation is detected, or the task is complete.
- Final reports must include changed files, checks run, result, and remaining risks.
- Keep final reports concise.

## Project Memory Files

Use memory files as lightweight external working memory. They supplement, but never replace, `AGENTS.md`, `docs/*`, or established `reports/*` guidance.

Priority order:

1. Current explicit user instruction
2. `AGENTS.md`
3. Existing project guidance in `docs/*` and relevant `reports/*`
4. `docs/decisions.md`
5. `docs/experiment_state.md`
6. `docs/working_memory.md`
7. `docs/handoff.md`
8. Scratchpad or temporary notes

Memory rules:

- Keep `docs/working_memory.md` short: current phase, current task, active files, open questions, next actions, and brief constraints only.
- Use `docs/decisions.md` for confirmed design decisions only; keep `docs/decision_log.md` as the formal human-controlled decision log.
- Use `docs/experiment_state.md` as the compact experiment ledger, preferably table-based.
- Use `docs/handoff.md` as a one-screen next-session handoff.
- Do not copy long rules, reports, papers, or reasoning into memory files.
- Do not use `AGENTS.md`, `docs/*`, or established `reports/*` as scratchpads.
- If a memory file conflicts with higher-priority guidance or current repository state, mark it briefly with `[CONFLICT ...]` or `[MISMATCH ...]` and follow the higher-priority source.
- During a running batch, do not delete, move, rename, merge, or clean result files or markdown files; only inspect or update memory notes when needed.
- Update memory files only when a decision is confirmed, experiment state changes, a new user constraint matters for future work, a failed attempt should not be repeated, or a session handoff is needed.

## Session lifecycle commands

Recognize the following user commands as session opening triggers:

- "세션오프닝"
- "세션 오프닝"
- "세션오프닝해줘"
- "세션 오프닝 해줘"
- "새 세션 시작"
- "다음 세션 시작"
- "session opening"
- "start session"
- "new session startup"
- "startup routine"

When a session opening trigger is detected:

1. Read `AGENTS.md`.
2. Read `docs/project_status.md` if present.
3. Read `docs/decision_log.md` if present.
4. Read `docs/experiment_sequence.md` if present.
5. Read `docs/leakage_checklist.md` if relevant.
6. Summarize the current project state in 5 lines or fewer.
7. List frozen decisions.
8. List open clinical/research decisions requiring user input.
9. List the next 3 recommended actions.
10. List immediate leakage or reproducibility risks.
11. Do not modify files yet unless the user explicitly asks.
12. Do not run training.
13. Do not use the test set.
14. Do not change labels, features, split logic, preprocessing behavior, metrics, thresholds, or model behavior.
15. Propose a Plan -> Diff -> Test -> Review workflow for the next step.
16. Ask only about decisions that truly require human clinical/research judgment.

Expected session opening response format:

Current state:

- ...

Frozen decisions:

- ...

Open decisions:

- ...

Next 3 actions:

1. ...
2. ...
3. ...

Immediate risks:

- ...

Proposed workflow:

- Plan:
- Diff:
- Test:
- Review:

Recognize the following user commands as session closing triggers:

- "세션클로징"
- "세션 클로징"
- "세션클로징해줘"
- "세션 클로징 해줘"
- "세션 종료"
- "오늘은 여기까지"
- "이제 자러갈게"
- "자러갈게"
- "마무리해줘"
- "closing routine"
- "wrap up"
- "end-of-day review"
- "session closing"
- "close session"

When a session closing trigger is detected:

1. Run the closing routine.
2. Update `docs/project_status.md` so the next session can continue without this chat history.
3. Update `docs/decision_log.md` if any human-controlled decisions changed.
4. Summarize what changed in this session.
5. Summarize experiments run in this session.
6. Record the current experiment phase.
7. Record the current best baseline and metric if available.
8. Record failed or incomplete experiments and likely reasons.
9. Record frozen decisions.
10. Record open decisions requiring user input.
11. Record known leakage risks.
12. Record known reproducibility risks.
13. Record known maintainability/refactoring issues.
14. Record the next 3 recommended actions.
15. Record things the next session should not do.
16. Do not run expensive training.
17. Do not change core model behavior.
18. Do not make new clinical/research decisions on the user's behalf.

Expected session closing response format:

Changed files:

- ...

Checks run:

- ...

Session summary:

- ...

Experiments:

- ...

Current state saved:

- ...

Need user input:

- ...

Risks:

- ...

Next 3 actions:

1. ...
2. ...
3. ...
