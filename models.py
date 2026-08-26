from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime

# ==========================================
# 1. Sub-Models for Data Structure Analysis
# ==========================================

class OperationCount(BaseModel):
    search: int = 0
    insert: int = 0
    delete: int = 0
    update: int = 0
    range_query: int = 0
    priority: int = 0

class WorkloadProfile(BaseModel):
    search: float = 0.0
    insert: float = 0.0
    delete: float = 0.0
    update: float = 0.0
    range_query: float = 0.0
    priority: float = 0.0

class RecommendationDetail(BaseModel):
    recommended: str
    time_complexity: str
    space_complexity: str
    rationale: str
    alternatives: List[str]

class BenchmarkMetric(BaseModel):
    execution_time_ms: float
    memory_kb: float


# ==========================================
# 2. Main MongoDB Document Schemas
# ==========================================

class VersionModel(BaseModel):
    """
    Represents a Version document stored in the 'versions' collection.
    """
    id: Optional[str] = Field(None, alias="_id")
    project_id: str
    version_number: int
    filename: str
    detected_language: str = "Unknown"
    
    # Analyzed metadata
    detected_ops: OperationCount = Field(default_factory=OperationCount)
    workload_profile: WorkloadProfile = Field(default_factory=WorkloadProfile)
    current_ds: List[str] = []
    
    # Engine output results
    battle_results: Dict[str, BenchmarkMetric] = {}
    recommendations: Dict[str, RecommendationDetail] = {}
    
    # Version diff tracking
    is_significant_change: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}


class ProjectModel(BaseModel):
    """
    Represents a Project document stored in the 'projects' collection.
    """
    id: Optional[str] = Field(None, alias="_id")
    name: str
    description: Optional[str] = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}