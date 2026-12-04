import json

from langchain_core.tools import tool

from src.Services.Ticket_Phase import ticket_service


def build_ticket_tools(user_id: str, role: str):
    """Expose only the ticket operations permitted for the request role."""

    @tool
    def create_ticket(subject: str, description: str) -> str:
        """Create a support ticket for the current user."""
        return json.dumps(ticket_service.create_ticket(user_id, subject, description))

    @tool
    def update_ticket_status(ticket_id: str, status: str) -> str:
        """Update the status of a ticket accessible to the current user."""
        return json.dumps(ticket_service.update_ticket_status(ticket_id, status, user_id, role))

    @tool
    def delete_ticket(ticket_id: str) -> str:
        """Delete a ticket accessible to the current user."""
        return json.dumps(ticket_service.delete_ticket(ticket_id, user_id, role))

    tools = [create_ticket, update_ticket_status, delete_ticket]

    if role == "admin":
        @tool
        def list_tickets() -> str:
            """List all support tickets. This is restricted to administrators."""
            return json.dumps(ticket_service.list_tickets())

        tools.append(list_tickets)

    return tools
