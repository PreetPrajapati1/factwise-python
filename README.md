# FactWise Team Project Planner

A Django-based project-planning API for users, teams, project boards, and tasks. The concrete API classes extend the supplied base interfaces and accept/return JSON strings as required by the assessment. A thin Django endpoint is also provided at `POST /api/<resource>/<method>/`.

## Design choices

- **Local JSON persistence:** each collection (`users`, `teams`, `boards`, `tasks`) is stored in a separate JSON file under `db/`. Writes use a temporary file followed by an atomic replace to reduce the chance of corrupting data after an interrupted write.
- **Stable identifiers:** UUID strings are used for IDs, avoiding collisions when records are created over time.
- **Validation at the API boundary:** invalid JSON, missing fields, overlong names/descriptions, duplicate names, unknown IDs, invalid statuses, and invalid relationships raise `ValueError` or `TypeError`.
- **Relationships:** a team admin must be an existing user; creating a team adds its admin as a member. Task assignees must belong to the board's team.
- **Timestamps:** current timestamps are stored in ISO-8601 UTC format. Board/task `creation_time` values supplied by the caller are preserved.
- **Task/board lifecycle:** new boards and tasks start `OPEN`; task status is restricted to `OPEN`, `IN_PROGRESS`, or `COMPLETE`; a board can close only after all its tasks are complete. Closed boards cannot accept tasks or task-status changes.
- **Exports:** `export_board` creates a readable UTF-8 text report under `out/`.

## Explicit assumptions

1. `add_task` in the supplied interface omits a board identifier. Since a task belongs to one board, requests must include `board_id`; `user_id` is treated as the assignee's user ID.
2. The `describe_user` docstring mentions a `description` field, but user creation only defines `name` and `display_name`. The implementation returns `name`, `display_name`, and `creation_time` rather than inventing a description.
3. Team and username uniqueness is case-insensitive to avoid confusing duplicates such as `Alice` and `alice`.
4. An empty description is accepted, but a description must still be a string and must not exceed the documented maximum length.
5. The 50-user limit applies to the resulting team membership and to each add/remove request.

## Setup

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python manage.py check
python manage.py runserver
```

The direct API classes can also be imported from `planner`:

```python
from planner import UserImplementation, TeamImplementation, ProjectBoardImplementation
```

The Django endpoint accepts POST requests such as `/api/users/create_user/` with a JSON request body. For methods with no request argument, use an empty JSON body. Direct class methods are the primary interface specified by the supplied base classes.

## Submission contents

Do not include generated files from `db/`, exported files from `out/`, Python caches, virtual environments, or imported libraries in the submission ZIP.
