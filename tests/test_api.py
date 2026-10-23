import json
import unittest
from pathlib import Path

from planner import UserImplementation, TeamImplementation, ProjectBoardImplementation
from planner.storage import DB_DIR

class PlannerApiSmokeTests(unittest.TestCase):
    def setUp(self):
        for collection in ("users", "teams", "boards", "tasks"):
            path = DB_DIR / f"{collection}.json"
            if path.exists():
                path.unlink()
        self.users = UserImplementation()
        self.teams = TeamImplementation()
        self.boards = ProjectBoardImplementation()

    def tearDown(self):
        for collection in ("users", "teams", "boards", "tasks"):
            path = DB_DIR / f"{collection}.json"
            if path.exists():
                path.unlink()

    def test_lifecycle_and_board_close_guard(self):
        user_id = json.loads(self.users.create_user(json.dumps({
            "name": "tester", "display_name": "Test User"
        })))["id"]
        team_id = json.loads(self.teams.create_team(json.dumps({
            "name": "team", "description": "demo", "admin": user_id
        })))["id"]
        board_id = json.loads(self.boards.create_board(json.dumps({
            "name": "board", "description": "demo", "team_id": team_id
        })))["id"]
        task_id = json.loads(self.boards.add_task(json.dumps({
            "board_id": board_id, "title": "task", "description": "demo",
            "user_id": user_id
        })))["id"]
        with self.assertRaises(ValueError):
            self.boards.close_board(json.dumps({"id": board_id}))
        self.boards.update_task_status(json.dumps({"id": task_id, "status": "COMPLETE"}))
        self.assertIsNone(self.boards.close_board(json.dumps({"id": board_id})))
        self.assertEqual(json.loads(self.boards.list_boards(json.dumps({"id": team_id}))), [])

    def test_duplicate_username_rejected(self):
        self.users.create_user(json.dumps({"name": "tester", "display_name": "One"}))
        with self.assertRaises(ValueError):
            self.users.create_user(json.dumps({"name": "TESTER", "display_name": "Two"}))

if __name__ == "__main__":
    unittest.main()
