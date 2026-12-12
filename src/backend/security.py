from fastapi import FastAPI,HTTPException
from jose import JWTError,jwt
from datetime import UTC,datetime,timedelta
app = FastAPI()

ALGORITHM = "HS256"
SECRET_KEY = "secret1234"

def create_token(username:str):
    expiry_date = datetime.utcnow() + timedelta(minutes=30)
    payload = {"name":username,"expiry_date":expiry_date.timestamp()}
    name = jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)
    return name

def validation(token:str):
    try:
        return jwt.decode(token,SECRET_KEY,algorithms=ALGORITHM)
    except JWTError:
        return {"error": JWTError}

@app.get("/")
def home(uname):
    return validation(uname)

@app.post("/hello1")
def init(uname:str):
    if(uname=="admin"):
        token = create_token(uname)
        return {"access_token":token}
    raise HTTPException(status_code=400,details="You dont have access to this Site")
