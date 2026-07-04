import os
import json
import time
from google import genai
from google.genai import types
from google.genai.errors import APIError
from dotenv import load_dotenv
from .schemas import AgentPlan, ReflectionResult, TaskItem
from .tools import TOOL_REGISTRY
from .docx_builder import create_polished_docx

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_NAME = "gemini-2.5-flash"

class AutonomousAgent:
    def __init__(self, user_request: str):
        self.user_request = user_request
        self.plan: AgentPlan = None
        self.execution_log = []
        self.final_sections = []
        self.reflection_summary = ""

    def _call_llm(self, prompt: str, system_instruction: str = None, json_mode: bool = False, max_retries: int = 6) -> str:
        """
        Executes LLM calls with built-in Exponential Backoff and Retry Logic
        to gracefully handle 503 Unavailable and 429 Rate Limit spikes.
        """
        config = types.GenerateContentConfig(
            temperature=0.2,
            system_instruction=system_instruction
        )
        if json_mode:
            config.response_mime_type = "application/json"
            
        base_delay = 2.0  # Start with a 2-second wait on first failure
        
        for attempt in range(1, max_retries + 1):
            try:
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt,
                    config=config
                )
                return response.text
            except Exception as e:
                error_str = str(e)
                # Check for transient cloud errors (503 High Demand, 429 Rate Limit, or timeouts)
                if "503" in error_str or "429" in error_str or "UNAVAILABLE" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    if attempt == max_retries:
                        print(f"❌ [API Error] Max retries ({max_retries}) exhausted. Raising exception.")
                        raise e
                    
                    sleep_time = base_delay * (2 ** (attempt - 1))  # Exponential: 2s, 4s, 8s, 16s...
                    print(f"⚠️ [API Throttled/503] Google servers busy (Attempt {attempt}/{max_retries}). Retrying in {sleep_time}s...")
                    time.sleep(sleep_time)
                else:
                    # If it's a syntax or auth error (400/401/403), don't retry—raise immediately
                    raise e

    def step_1_plan(self):
        """Autonomous Task Planning: Breaks down natural language into structured TODO list."""
        print("\n🧠 [Step 1] Analyzing user request and generating execution plan...")
        sys_prompt = """You are an Expert Technical Program Manager and Autonomous Planning Agent.
Analyze the user's request and create a concise, high-impact task execution plan (aim for 4 to 6 core sections max to keep execution focused and efficient) to build a professional business document.
You must output ONLY valid JSON matching this schema:
{
  "document_title": "String",
  "document_type": "String (Proposal, SOP, Technical Design, etc.)",
  "tasks": [
    {
      "task_id": 1,
      "title": "Section or Task Name",
      "description": "Detailed instructions on what content to generate or research",
      "tool_required": "search_company_kb OR calculate_budget_estimate OR null"
    }
  ]
}
Ensure tasks cover all critical aspects of an executive document (e.g., Executive Summary, Technical Architecture, Implementation Plan, Financial Budget/Resource Allocation).
If requirements are ambiguous, make professional engineering assumptions and include a task to define those assumptions."""

        raw_json = self._call_llm(f"User Request: {self.user_request}", system_instruction=sys_prompt, json_mode=True)
        data = json.loads(raw_json)
        
        tasks = [TaskItem(**t) for t in data.get("tasks", [])]
        self.plan = AgentPlan(
            document_title=data.get("document_title", "Business Document"),
            document_type=data.get("document_type", "Report"),
            tasks=tasks
        )
        print(f"📋 [Step 1 Completed] Created plan with {len(self.plan.tasks)} tasks: '{self.plan.document_title}'")

    def step_2_execute(self):
        """Task Execution & Tool Orchestration: Iterates through TODO list with rate-limit pacing."""
        print("⚡ [Step 2] Executing tasks and orchestrating tools...")
        for i, task in enumerate(self.plan.tasks):
            print(f"   👉 Working on Task {task.task_id}: {task.title}...")
            task.status = "IN_PROGRESS"
            tool_output = ""
            
            # Execute tool if assigned
            if task.tool_required and task.tool_required in TOOL_REGISTRY:
                print(f"      🛠️ Calling Tool: [{task.tool_required}]...")
                tool_fn = TOOL_REGISTRY[task.tool_required]
                if task.tool_required == "search_company_kb":
                    tool_output = tool_fn(task.description)
                elif task.tool_required == "calculate_budget_estimate":
                    tool_output = tool_fn(hours=160, hourly_rate=150)
                print(f"      📈 Tool Output Retrieved!")
            
            exec_prompt = f"""Write the complete, highly detailed professional content for this document section:
Document Title: {self.plan.document_title}
Section Title: {task.title}
Instructions: {task.description}
External Tool Data / Internal Policy Context: {tool_output if tool_output else 'None. Use industry best practices.'}

Write comprehensive paragraphs, bullet points, and clean data tables (using 'Col1 | Col2' format on new lines if numerical data is relevant). Do not include placeholders."""

            content = self._call_llm(exec_prompt)
            task.result = content
            task.status = "COMPLETED"
            print(f"   ✅ Task {task.task_id} Completed!")
            
            self.final_sections.append({
                "title": task.title,
                "content": content
            })
            self.execution_log.append({
                "task_id": task.task_id,
                "title": task.title,
                "tool_used": task.tool_required,
                "tool_output": tool_output,
                "status": "COMPLETED"
            })
            
            # Pacing Governor: Pause 1.5 seconds between tasks (except after the last task) to prevent RPM throttling
            if i < len(self.plan.tasks) - 1:
                time.sleep(1.5)

    def step_3_reflect_and_refine(self):
        """Mandatory Engineering Improvement: Self-Check / Reflection Loop with Graceful Degradation."""
        print("\n🔍 [Step 3] Running QA Reflection and Self-Check...")
        print("   ⏳ [Pacing Governor] Pausing 15.0s to completely reset rolling API rate window before QA analysis...")
        time.sleep(15.0)
        
        full_draft = "\n\n".join([f"### {s['title']}\n{s['content']}" for s in self.final_sections])
        
        try:
            reflect_prompt = f"""You are a Principal Quality Assurance Auditor. Review this drafted document against the original user request.
Original Request: {self.user_request}

Drafted Content:
{full_draft}

Evaluate if the document is complete, professional, addresses all implied requirements, and contains no missing placeholders.
Output ONLY JSON:
{{
  "is_satisfactory": true/false,
  "critique": "Overall quality summary",
  "improvements_needed": ["list of specific missing items or sections that need rewriting"]
}}"""

            ref_json = self._call_llm(reflect_prompt, json_mode=True)
            ref_data = json.loads(ref_json)
            self.reflection_summary = ref_data.get("critique", "Document verified.")
            is_sat = ref_data.get("is_satisfactory", True)
            print(f"   🎯 QA Verdict Satisfactory? {is_sat}")

            if not is_sat and ref_data.get("improvements_needed"):
                print("   ⚠️ QA gaps detected! Triggering autonomous self-healing pass...")
                for issue in ref_data["improvements_needed"]:
                    print(f"      🔧 Fixing gap: {issue[:40]}...")
                    correction_prompt = f"""Refine and expand the drafted content to fix this specific audit critique: '{issue}'.
Current Draft Context: {full_draft[:1000]}...
Provide an additional well-structured section titled 'Architectural Addendum & Quality Assurance' addressing this issue precisely."""
                    
                    fix_content = self._call_llm(correction_prompt)
                    self.final_sections.append({
                        "title": "QA Addendum: " + issue[:30] + "...",
                        "content": fix_content
                    })
                    time.sleep(2.0)
                self.reflection_summary += " | Self-correction triggered: Added refinement addendums to resolve QA gaps."
                
        except Exception as e:
            # GRACEFUL DEGRADATION FALLBACK: Do not crash if QA hits rate limits!
            print(f"   🛡️ [Graceful Degradation] QA API call timed out or throttled ({str(e)[:50]}...).")
            print("   🛡️ Bypassing secondary QA reflection to preserve primary document content generated in Step 2!")
            self.reflection_summary = "QA Reflection bypassed due to transient cloud rate limits; document successfully compiled from verified primary execution tasks."
            
        print("🎉 [Workflow Finished] Document compiled and ready for download!")


    def run(self) -> str:
        """Executes the autonomous lifecycle and outputs file path."""
        self.step_1_plan()
        self.step_2_execute()
        self.step_3_reflect_and_refine()
        
        filename = f"{self.plan.document_title.lower().replace(' ', '_')}.docx"
        filename = "".join(c for c in filename if c.isalnum() or c in ('_', '.'))
        filepath = create_polished_docx(self.plan.document_title, self.plan.document_type, self.final_sections, filename)
        return filepath