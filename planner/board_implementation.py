"""Concrete project-board and task API implementation."""
from pathlib import Path
from project_board_base import ProjectBoardBase
from .common import parse_request, json_result, new_id, now_string, required_string, supplied_time
from .storage import read_all, write_all, require_by_id

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)

class ProjectBoardImplementation(ProjectBoardBase):
    def create_board(self, request: str):
        data = parse_request(request)
        name = required_string(data, "name", 64)
        description = required_string(data, "description", 128, allow_empty=True)
        team_id = data.get("team_id")
        require_by_id("teams", team_id, "Team")
        boards = read_all("boards")
        if any(b["team_id"] == team_id and b["name"].casefold() == name.casefold() for b in boards):
            raise ValueError("Board name must be unique within a team")
        board_id = new_id()
        boards.append({"id": board_id, "name": name, "description": description,
                       "team_id": team_id, "creation_time": supplied_time(data),
                       "status": "OPEN", "end_time": None})
        write_all("boards", boards)
        return json_result({"id": board_id})

    def close_board(self, request: str) -> str:
        data = parse_request(request)
        board = require_by_id("boards", data.get("id"), "Board")
        if board["status"] == "CLOSED":
            raise ValueError("Board is already closed")
        tasks = [t for t in read_all("tasks") if t["board_id"] == board["id"]]
        if any(t["status"] != "COMPLETE" for t in tasks):
            raise ValueError("Board can only be closed when all tasks are COMPLETE")
        boards = read_all("boards")
        for i, b in enumerate(boards):
            if b["id"] == board["id"]:
                boards[i]["status"], boards[i]["end_time"] = "CLOSED", now_string()
                break
        write_all("boards", boards)
        return None

    def add_task(self, request: str) -> str:
        data = parse_request(request)
        title = required_string(data, "title", 64)
        description = required_string(data, "description", 128, allow_empty=True)
        board_id = data.get("board_id")
        if not isinstance(board_id, str) or not board_id:
            raise ValueError("'board_id' is required to identify the board")
        board = require_by_id("boards", board_id, "Board")
        if board["status"] != "OPEN":
            raise ValueError("Tasks can only be added to an OPEN board")
        user_id = data.get("user_id")
        require_by_id("users", user_id, "User")
        team = require_by_id("teams", board["team_id"], "Team")
        if user_id not in team["users"]:
            raise ValueError("Task assignee must be a member of the board's team")
        tasks = read_all("tasks")
        if any(t["board_id"] == board_id and t["title"].casefold() == title.casefold() for t in tasks):
            raise ValueError("Task title must be unique within a board")
        task_id = new_id()
        tasks.append({"id": task_id, "board_id": board_id, "title": title,
                      "description": description, "user_id": user_id,
                      "creation_time": supplied_time(data), "status": "OPEN"})
        write_all("tasks", tasks)
        return json_result({"id": task_id})

    def update_task_status(self, request: str):
        data = parse_request(request)
        task = require_by_id("tasks", data.get("id"), "Task")
        status = data.get("status")
        if status not in {"OPEN", "IN_PROGRESS", "COMPLETE"}:
            raise ValueError("status must be OPEN, IN_PROGRESS, or COMPLETE")
        board = require_by_id("boards", task["board_id"], "Board")
        if board["status"] != "OPEN":
            raise ValueError("Cannot update tasks on a CLOSED board")
        tasks = read_all("tasks")
        for i, t in enumerate(tasks):
            if t["id"] == task["id"]:
                tasks[i]["status"] = status
                break
        write_all("tasks", tasks)
        return None

    def list_boards(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")
        require_by_id("teams", team_id, "Team")
        return json_result([{"id": b["id"], "name": b["name"]}
                            for b in read_all("boards")
                            if b["team_id"] == team_id and b["status"] == "OPEN"])

    def export_board(self, request: str) -> str:
        data = parse_request(request)
        board = require_by_id("boards", data.get("id"), "Board")
        team = require_by_id("teams", board["team_id"], "Team")
        users = {u["id"]: u for u in read_all("users")}
        tasks = sorted([t for t in read_all("tasks") if t["board_id"] == board["id"]],
                       key=lambda t: (t["creation_time"], t["title"].casefold()))
        lines = ["=" * 72, f"PROJECT BOARD: {board['name']}", "=" * 72,
                 f"Team        : {team['name']}",
                 f"Description : {board['description'] or '(none)'}",
                 f"Status      : {board['status']}",
                 f"Created     : {board['creation_time']}",
                 f"Closed      : {board['end_time'] or 'Not closed'}", "",
                 f"TASKS ({len(tasks)})", "-" * 72]
        if not tasks:
            lines.append("No tasks have been added to this board.")
        for n, task in enumerate(tasks, 1):
            assignee = users.get(task["user_id"], {}).get("display_name", "Unknown user")
            lines.extend([f"{n}. {task['title']} [{task['status']}]",
                          f"   Assignee   : {assignee}",
                          f"   Created    : {task['creation_time']}",
                          f"   Description: {task['description'] or '(none)'}", ""])
        lines.append("=" * 72)
        filename = f"board_{board['id']}.txt"
        with (OUT_DIR / filename).open("w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        return json_result({"out_file": filename})
