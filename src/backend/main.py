from fastapi import FastAPI,Request,HTTPException
from fastapi.middleware.cors import CORSMiddleware
import backend.agent as agent
from langchain.messages import HumanMessage
from pydantic import BaseModel
from slowapi import Limiter,_rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import datetime

limiter = Limiter(key_func=lambda r: r.headers.get("X-Real-IP",r.client.host))
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded,_rate_limit_exceeded_handler)

usage = {"day":None,"count":0}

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
@limiter.limit("5/minute;30/day")
async def initalization(request:ChatRequest):
    today = datetime.date.today()

    if usage["day"] != today:
        usage.update(day=today,count=0)

    if usage["count"] >= 300:
        raise HTTPException(503,"Daily Limit Reached")
    
    usage["count"] += 1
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