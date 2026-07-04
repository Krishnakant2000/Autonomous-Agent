from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class AgentRequest(BaseModel):
    request: str = Field(..., description="Natural language request from the user", example="Create a project proposal for migrating our database to AWS.")

class TaskItem(BaseModel):
    task_id: int
    title: str
    description: str
    tool_required: Optional[str] = None
    status: str = "PENDING"  # PENDING, IN_PROGRESS, COMPLETED
    result: Optional[str] = None

class AgentPlan(BaseModel):
    document_title: str
    document_type: str
    tasks: List[TaskItem]

class ReflectionResult(BaseModel):
    is_satisfactory: bool
    critique: str
    improvements_needed: List[str]

class AgentResponse(BaseModel):
    status: str
    message: str
    execution_plan: List[Dict[str, Any]]
    reflection_summary: str
    document_url: str