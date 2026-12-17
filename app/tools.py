"""Read-only tools for an entirely fictional service desk."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

TICKETS = (
    {"id": "SVC-101", "customer": "Northstar Labs (fictional)", "topic": "Instrument calibration", "status": "open", "priority": "high"},
    {"id": "SVC-102", "customer": "Cedar Diagnostics (fictional)", "topic": "Replacement sensor", "status": "in_progress", "priority": "medium"},
    {"id": "SVC-103", "customer": "Summit Analytics (fictional)", "topic": "Preventive maintenance", "status": "closed", "priority": "low"},
)

class Lookup(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ticket_id: str = Field(pattern=r"^SVC-[0-9]{3}$")

class ListByStatus(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["open", "in_progress", "closed", "all"]

SCHEMAS = [
    {"type": "function", "name": "get_ticket", "description": "Look up a fictional ticket by its exact ID.", "strict": True,
     "parameters": {"type": "object", "properties": {"ticket_id": {"type": "string"}}, "required": ["ticket_id"], "additionalProperties": False}},
    {"type": "function", "name": "list_tickets", "description": "List fictional tickets by status.", "strict": True,
     "parameters": {"type": "object", "properties": {"status": {"type": "string", "enum": ["open", "in_progress", "closed", "all"]}}, "required": ["status"], "additionalProperties": False}},
]

def execute(name: str, args: dict) -> dict:
    if name == "get_ticket":
        request = Lookup.model_validate(args)
        ticket = next((t for t in TICKETS if t["id"] == request.ticket_id), None)
        return {"ticket": dict(ticket) if ticket else None}
    if name == "list_tickets":
        request = ListByStatus.model_validate(args)
        tickets = [dict(t) for t in TICKETS if request.status == "all" or t["status"] == request.status]
        return {"tickets": tickets, "count": len(tickets)}
    raise ValueError("Unknown tool")
