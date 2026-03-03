from pydantic import BaseModel
from typing import Optional

class X(BaseModel):
    github_username: Optional[str] = None

print(X())
