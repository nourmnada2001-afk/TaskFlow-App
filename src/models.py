from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, examples=["Finish DevOps assignment"])
    priority: Priority = Field(default=Priority.medium, examples=["high"])
    category: Optional[str] = Field(default="General", max_length=60, examples=["Study"])

    @field_validator("title")
    @classmethod
    def strip_and_validate_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Task title cannot be blank.")
        return cleaned

    @field_validator("category")
    @classmethod
    def normalize_category(cls, value: Optional[str]) -> str:
        cleaned = (value or "").strip()
        return cleaned or "General"


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    priority: Optional[Priority] = Field(default=None)
    category: Optional[str] = Field(default=None, max_length=60)
    completed: Optional[bool] = Field(default=None)

    @field_validator("title")
    @classmethod
    def validate_optional_title(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Task title cannot be blank.")
        return cleaned

    @field_validator("category")
    @classmethod
    def validate_optional_category(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or "General"


class TaskResponse(BaseModel):
    id: int
    title: str
    priority: Priority
    category: str
    completed: bool
    created_at: str
    updated_at: str


class HealthResponse(BaseModel):
    status: str
