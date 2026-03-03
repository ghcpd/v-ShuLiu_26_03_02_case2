from pydantic import BaseModel
from typing import Optional

class A(BaseModel):
    x: Optional[str] = None

print(A())
