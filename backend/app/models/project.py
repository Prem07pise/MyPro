from pydantic import BaseModel
from typing import Optional, Literal, List
from datetime import datetime


ProgressStage = Literal["idea", "architecture", "workflow", "docs"]


class ProjectBase(BaseModel):
    name: str
    description: str


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    progress_stage: Optional[ProgressStage] = None


class Project(ProjectBase):
    project_id: str
    owner_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    progress_stage: ProgressStage = "idea"
    innovation_score: Optional[int] = None
    confidence_score: Optional[int] = None
    
    model_config = {"from_attributes": True}


class ProjectList(BaseModel):
    projects: List[Project]
    total: int
    limit: int
    offset: int


class DeleteResponse(BaseModel):
    message: str
    deleted_at: str
    recovery_deadline: str
