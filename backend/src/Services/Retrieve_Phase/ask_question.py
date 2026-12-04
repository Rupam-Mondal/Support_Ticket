import json
import os

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, ToolMessage
from src.config.prompt import get_prompt
from src.Services.Retrieve_Phase.similarities_search import retrieve_chunks
from src.Services.Ticket_Phase.ticket_tools import build_ticket_tools
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

llm = init_chat_model(
    model="gemini-3.5-flash-lite",
    model_provider="google_genai",
    api_key=api_key 
)

async def llm_response(query: str, user_id: str, role: str):
    query = query.strip()
    if not query:
        raise ValueError("Question cannot be empty.")

    retrieved = retrieve_chunks(query, k=4)
    context = "\n\n".join(document.page_content for document, _ in retrieved)
    if not context:
        context = "No relevant approved runbook was retrieved."

    tools = build_ticket_tools(user_id, role)
    tools_by_name = {tool.name: tool for tool in tools}
    messages = [HumanMessage(content=get_prompt(query, context, role))]
    llm_with_tools = llm.bind_tools(tools)

    for _ in range(3):
        response = llm_with_tools.invoke(messages)
        messages.append(response)
        if not response.tool_calls:
            return {"answer": str(response.content)}

        for tool_call in response.tool_calls:
            tool = tools_by_name.get(tool_call["name"])
            if tool is None:
                result = json.dumps({"error": "This tool is not available for your role."})
            else:
                try:
                    result = tool.invoke(tool_call["args"])
                except (ValueError, RuntimeError) as error:
                    result = json.dumps({"error": str(error)})

            messages.append(ToolMessage(content=result, tool_call_id=tool_call["id"]))

    response = llm.invoke(messages)
    return {"answer": str(response.content)}

