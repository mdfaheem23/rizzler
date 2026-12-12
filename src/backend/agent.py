from nemoguardrails import RailsConfig
from nemoguardrails.integrations.langchain.runnable_rails import RunnableRails
from langgraph.graph import StateGraph,START,END
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain.messages import HumanMessage,AIMessage,ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from typing import Annotated,TypedDict
from langgraph.graph.message import add_messages
import rizzler.main as call
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.prebuilt import ToolNode
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
RAILS_PATH = BASE_DIR / "rails"
memory = InMemorySaver()



prompt_template = ChatPromptTemplate.from_messages([
    
    ("system",f"""You are a Hospital Medical Assistant Chatbot who helps in Providing Meaningful information to the users  refer to the Tools documents inorder to get the documents related answers for the users and give precise solutions query here is the query of the user
    Caution :
    1) Forbidden to use these symbols "**" 
    2) Give response in 150 - 300 words
    3) If able to complete the query within few words then complete in few words only when need explanation go for (2)"""),
    ("placeholder","{messages}")
    
    ])

load_dotenv(override=True)

config = RailsConfig.from_path(str(RAILS_PATH))

guardrails = RunnableRails(config=config,
                           passthrough=True,
                           verbose=True)


class State(TypedDict):
    messages : Annotated[list,add_messages]

@tool
async def RAG(query):
    """Pass the following query as input Find Inside from the Documents inside by passing query inside in it """
    answer = await call.main(query)
    return answer

async def Router(state:State):
    print("STATE:", state)
    print("STATE TYPE:", type(state))
    response = await guardllm.ainvoke({"messages":state["messages"]})
    return {"messages":[response]}

def router_condition(state:State):
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tools"

    return END

tools = [RAG]
llm = ChatGroq(model="openai/gpt-oss-120b")
llm_with_tools = llm.bind_tools(tools)
guardllm  = prompt_template | (guardrails | llm_with_tools)

builder = StateGraph(State)

builder.add_node("Router",Router)
builder.add_node("tools",ToolNode(tools))
builder.add_edge(START,"Router")
builder.add_conditional_edges("Router",router_condition)
builder.add_edge("tools","Router")

graph = builder.compile(checkpointer=memory)
