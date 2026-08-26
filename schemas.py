from pydantic import BaseModel
from typing import Optional

class ProjectCreateSchema(BaseModel):
    name: str
    description: Optional[str] = ""

class VersionUploadSchema(BaseModel):
    project_id: str