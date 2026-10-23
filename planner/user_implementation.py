"""Concrete user API implementation."""
from user_base import UserBase
from .common import parse_request, json_result, new_id, now_string, required_string
from .storage import read_all, write_all, require_by_id

class UserImplementation(UserBase):
    def create_user(self, request: str) -> str:
        data = parse_request(request)
        name = required_string(data, "name", 64)
        display_name = required_string(data, "display_name", 64)
        users = read_all("users")
        if any(u["name"].casefold() == name.casefold() for u in users):
            raise ValueError("Username must be unique")
        user_id = new_id()
        users.append({"id": user_id, "name": name, "display_name": display_name,
                      "creation_time": now_string()})
        write_all("users", users)
        return json_result({"id": user_id})

    def list_users(self) -> str:
        return json_result([{"name": u["name"], "display_name": u["display_name"],
                             "creation_time": u["creation_time"]}
                            for u in read_all("users")])

    def describe_user(self, request: str) -> str:
        data = parse_request(request)
        user = require_by_id("users", data.get("id"), "User")
        # The starter docstring says "description", but user creation defines display_name.
        # Return the actual user field instead of inventing a description.
        return json_result({"name": user["name"], "display_name": user["display_name"],
                            "creation_time": user["creation_time"]})

    def update_user(self, request: str) -> str:
        data = parse_request(request)
        user = require_by_id("users", data.get("id"), "User")
        patch = data.get("user")
        if not isinstance(patch, dict):
            raise ValueError("'user' must be an object")
        if "name" in patch and patch["name"] != user["name"]:
            raise ValueError("Username cannot be updated")
        if "display_name" in patch:
            user["display_name"] = required_string(patch, "display_name", 128)
        users = read_all("users")
        for i, record in enumerate(users):
            if record["id"] == user["id"]:
                users[i] = user
                break
        write_all("users", users)
        return None

    def get_user_teams(self, request: str) -> str:
        data = parse_request(request)
        user = require_by_id("users", data.get("id"), "User")
        teams = read_all("teams")
        return json_result([{"name": t["name"], "description": t["description"],
                             "creation_time": t["creation_time"]}
                            for t in teams if user["id"] in t["users"]])
