from pydantic import BaseModel, Field
from typing import Optional

class CreateItemDTO(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    qty: int = Field(ge=0)

class UpdateItemDTO(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    qty: Optional[int] = Field(default=None, ge=0)
