# Session Lifecycle Routines

## Opening Triggers

Run the session opening routine when the user says:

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

## Opening Actions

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

## Expected Opening Output Format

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

## Closing Triggers

Run the session closing routine when the user says:

- "I'm going to sleep"
- "I'm done for today"
- "세션클로징"
- "세션 클로징"
- "세션클로징해줘"
- "세션 클로징 해줘"
- "세션 종료"
- "closing routine"
- "wrap up"
- "end-of-day review"
- "session closing"
- "close session"
- "오늘은 여기까지"
- "이제 자러갈게"
- "자러갈게"
- "마무리해줘"

## Closing Actions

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

## Expected Closing Output Format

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

## Documentation Updates

During closing, update these files where appropriate:

- `docs/project_status.md`
- `docs/decision_log.md`

Do not update these files during opening unless the user explicitly asks for edits.
