# Status Update Protocol

This file defines when project memory/status files must be updated. It
supplements `AGENTS.md`; if the two disagree, follow `AGENTS.md`.

## File Roles

- `docs/working_memory.md`: short active-session memory.
- `docs/experiment_state.md`: compact experiment ledger.
- `docs/decisions.md`: compact index of active confirmed decisions.
- `docs/decision_log.md`: formal human-controlled decision log.
- `docs/project_status.md`: concise handoff state for future sessions.
- `docs/handoff.md`: one-screen next-session handoff.
- `docs/*_library_*.md`: archived history/reference, not active task state.

## Update Triggers

Update `working_memory.md` when:

- the current phase changes;
- the immediate task changes;
- a blocker is discovered or cleared;
- a next action changes;
- a current-session constraint must not be forgotten.

Update `experiment_state.md` when:

- an experiment starts, completes, fails, is paused, or is invalidated;
- a result file is verified;
- an artifact path becomes current or superseded;
- a running-batch caution changes.

Update `decision_log.md` when:

- the user approves a study-design decision;
- a decision is superseded;
- a decision is reopened and needs user input.

Update `project_status.md` when:

- ending/closing a session;
- beginning a new major phase;
- alignment-gate status changes;
- formal training is paused or unpaused;
- more than one work session has passed since the last update.

Update `handoff.md` when:

- the user says a closing/session-ending phrase;
- the next session needs to resume without chat history.

## Anti-Drift Rules

- Do not let `working_memory.md` exceed roughly 1-2 screens. Archive old text
  into a `*_library_YYYY_MM_DD.md` file if needed.
- Do not store long experiment histories in `project_status.md`; summarize and
  point to `experiment_state.md` or report files.
- Do not duplicate entire policies across files. Record the canonical source
  and short implications only.
- Any alignment check must include both execution alignment and status-document
  freshness. A stale `project_status.md` or `working_memory.md` is an alignment
  failure even if scripts are correct.
- Active/tracked markdown files are defined in `docs/document_inventory.md`.
  If a markdown file is not active/tracked, do not treat it as current policy
  unless it is first promoted and indexed.
- If status files disagree, follow this priority:
  current user instruction -> `AGENTS.md` -> active checklist/report plan ->
  `docs/decisions.md` -> `docs/experiment_state.md` ->
  `docs/working_memory.md` -> archives.

## Pre-Training Status Gate

Before any formal train-CV batch, model-wise grid, expensive training, or
held-out evaluation:

1. Read `AGENTS.md`.
2. Read `docs/project_status.md`.
3. Read `docs/working_memory.md`.
4. Read `docs/experiment_state.md`.
5. Read `docs/decisions.md` and `docs/decision_log.md`.
6. Read active checklists, especially
   `reports/preprocessing_audit/script_alignment_checklist.md`.
7. Confirm these files agree on:
   - current phase;
   - whether training is paused;
   - current formal artifact paths;
   - QC branch and exclusion policy;
   - model-wise vs legacy runner status;
   - metric and selection policy;
   - held-out final-test status.
8. If they do not agree, update status docs or stop and ask the user before
   training.

## Minimum Closing Checklist

Before ending a substantial session:

1. Update `working_memory.md`.
2. Update `experiment_state.md` if any experiment/artifact status changed.
3. Update `decision_log.md` if any human-controlled decision changed.
4. Update `project_status.md` if phase/gate/current plan changed.
5. Update `handoff.md` if the user requested session closing.
