from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
import os
from .schemas import AgentRequest, AgentResponse
from .agent import AutonomousAgent

app = FastAPI(
    title="Autonomous AI Agent API",
    description="End-to-End Autonomous Planning, Execution, Reflection, and DocX Generation Engine.",
    version="1.0.0"
)

@app.post("/agent", response_model=AgentResponse, status_code=status.HTTP_200_OK)
async def execute_agent(payload: AgentRequest):
    if not payload.request or len(payload.request.strip()) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Request string too short. Please provide a descriptive task."
        )
    
    try:
        agent = AutonomousAgent(user_request=payload.request)
        filepath = agent.run()
        
        return AgentResponse(
            status="SUCCESS",
            message="Autonomous agent successfully planned, executed tasks, validated output via reflection, and compiled document.",
            execution_plan=agent.execution_log,
            reflection_summary=agent.reflection_summary,
            document_url=f"/download/{os.path.basename(filepath)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent Execution Failed during autonomous workflow: {str(e)}"
        )

@app.get("/download/{filename}")
async def download_document(filename: str):
    filepath = os.path.join("outputs", filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(
        path=filepath, 
        filename=filename, 
        media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    )

@app.get("/")
async def root():
    return {
        "status": "Online", 
        "message": "Autonomous AI Agent API is running. Visit http://127.0.0.1:8000/docs to test the system!"
    }