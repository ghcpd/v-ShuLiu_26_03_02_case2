from pydantic import BaseModel
from enum import Enum
from typing import List

class UserRole(str, Enum):
    GATEKEEPER = "gatekeeper"
    BOT = "bot"

class User(BaseModel):
    username: str
    github_username: str = None
    slack_username: str = None
    email: str = None
    roles: List[UserRole] = []

print(User())
