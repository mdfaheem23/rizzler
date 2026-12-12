from fastapi import FastAPI,Request
from fastapi.middleware.cors import CORSMiddleware
import backend.agent as agent
from langchain.messages import HumanMessage
from pydantic import BaseModel
app = FastAPI()

class ChatRequest(BaseModel):
    message:str
    thread_id:str

origins = [
    "http://127.0.0.1:5500/hello",
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://localhost:8000/hello"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["*"]
)

@app.post("/hello")
async def initalization(request:ChatRequest):
    config = {
        "configurable" : {
            "thread_id" : request.thread_id
        }
    }
    message = request.message
    response = await agent.graph.ainvoke({
        "messages":[HumanMessage(content=message)]
    },config=config)
    print(response["messages"][-1].content)
    return {"message": response["messages"][-1].content}


@app.get("/")
def initial():
    return {"message":"server Started"}