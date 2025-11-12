from pydantic import BaseModel, Field
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4

class CreateItemDTO(BaseModel):
    id: UUID
    collection_id: UUID
    embedding: List[float] = field(default_factory=list)
    document: str = ""
    cmetadata: Optional[Dict[str, Any]] = None

class UpdateItemDTO(BaseModel):
    id: UUID
    collection_id: UUID
    embedding: List[float] = field(default_factory=list)
    document: str = ""
    cmetadata: Optional[Dict[str, Any]] = None
