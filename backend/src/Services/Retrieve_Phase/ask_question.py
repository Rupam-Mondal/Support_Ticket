import json
import os

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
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
    llm_with_tools = llm.bind_tools(tools)
    response = llm_with_tools.invoke([HumanMessage(content=get_prompt(query, context, role))])

    if not response.tool_calls:
        return {"answer": str(response.content)}

    tool_results = []
    for tool_call in response.tool_calls:
        tool = tools_by_name.get(tool_call["name"])
        if tool is None:
            result = {"error": "This tool is not available for your role."}
        else:
            try:
                result = json.loads(tool.invoke(tool_call["args"]))
            except (ValueError, RuntimeError) as error:
                result = {"error": str(error)}
        tool_results.append(result)

    return {"answer": json.dumps(tool_results)}

