"""Concrete team API implementation."""
from team_base import TeamBase
from .common import parse_request, json_result, new_id, now_string, required_string
from .storage import read_all, write_all, require_by_id

class TeamImplementation(TeamBase):
    def create_team(self, request: str) -> str:
        data = parse_request(request)
        name = required_string(data, "name", 64)
        description = required_string(data, "description", 128, allow_empty=True)
        admin_id = data.get("admin")
        users = read_all("users")
        if not isinstance(admin_id, str) or not any(u["id"] == admin_id for u in users):
            raise ValueError("Admin must be an existing user")
        teams = read_all("teams")
        if any(t["name"].casefold() == name.casefold() for t in teams):
            raise ValueError("Team name must be unique")
        team_id = new_id()
        teams.append({"id": team_id, "name": name, "description": description,
                      "admin": admin_id, "users": [admin_id],
                      "creation_time": now_string()})
        write_all("teams", teams)
        return json_result({"id": team_id})

    def list_teams(self) -> str:
        return json_result([{"name": t["name"], "description": t["description"],
                             "creation_time": t["creation_time"], "admin": t["admin"]}
                            for t in read_all("teams")])

    def describe_team(self, request: str) -> str:
        data = parse_request(request)
        t = require_by_id("teams", data.get("id"), "Team")
        return json_result({"name": t["name"], "description": t["description"],
                            "creation_time": t["creation_time"], "admin": t["admin"]})

    def update_team(self, request: str) -> str:
        data = parse_request(request)
        team = require_by_id("teams", data.get("id"), "Team")
        patch = data.get("team")
        if not isinstance(patch, dict):
            raise ValueError("'team' must be an object")
        teams = read_all("teams")
        if "name" in patch:
            name = required_string(patch, "name", 64)
            if any(t["id"] != team["id"] and t["name"].casefold() == name.casefold() for t in teams):
                raise ValueError("Team name must be unique")
            team["name"] = name
        if "description" in patch:
            team["description"] = required_string(patch, "description", 128, allow_empty=True)
        if "admin" in patch:
            admin_id = patch["admin"]
            if not isinstance(admin_id, str) or not any(u["id"] == admin_id for u in read_all("users")):
                raise ValueError("Admin must be an existing user")
            team["admin"] = admin_id
            if admin_id not in team["users"]:
                if len(team["users"]) >= 50:
                    raise ValueError("A team cannot have more than 50 users")
                team["users"].append(admin_id)
        for i, t in enumerate(teams):
            if t["id"] == team["id"]:
                teams[i] = team
                break
        write_all("teams", teams)
        return None

    def add_users_to_team(self, request: str):
        data = parse_request(request)
        team = require_by_id("teams", data.get("id"), "Team")
        new_users = data.get("users")
        if not isinstance(new_users, list) or any(not isinstance(x, str) for x in new_users):
            raise ValueError("'users' must be a list of user IDs")
        if len(new_users) > 50:
            raise ValueError("At most 50 users may be supplied at once")
        all_users = read_all("users")
        valid_ids = {u["id"] for u in all_users}
        missing = [uid for uid in new_users if uid not in valid_ids]
        if missing:
            raise ValueError(f"Unknown user ID(s): {', '.join(missing)}")
        updated = list(team["users"])
        for uid in new_users:
            if uid not in updated:
                updated.append(uid)
        if len(updated) > 50:
            raise ValueError("A team cannot have more than 50 users")
        teams = read_all("teams")
        for i, t in enumerate(teams):
            if t["id"] == team["id"]:
                teams[i]["users"] = updated
                break
        write_all("teams", teams)
        return None

    def remove_users_from_team(self, request: str):
        data = parse_request(request)
        team = require_by_id("teams", data.get("id"), "Team")
        remove_ids = data.get("users")
        if not isinstance(remove_ids, list) or any(not isinstance(x, str) for x in remove_ids):
            raise ValueError("'users' must be a list of user IDs")
        if len(remove_ids) > 50:
            raise ValueError("At most 50 users may be supplied at once")
        teams = read_all("teams")
        for i, t in enumerate(teams):
            if t["id"] == team["id"]:
                teams[i]["users"] = [uid for uid in t["users"] if uid not in remove_ids]
                break
        write_all("teams", teams)
        return None

    def list_team_users(self, request: str):
        data = parse_request(request)
        team = require_by_id("teams", data.get("id"), "Team")
        users = read_all("users")
        by_id = {u["id"]: u for u in users}
        return json_result([{"id": uid, "name": by_id[uid]["name"],
                             "display_name": by_id[uid]["display_name"]}
                            for uid in team["users"] if uid in by_id])
