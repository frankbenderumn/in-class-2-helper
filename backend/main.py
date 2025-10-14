import os
import random

from fastapi import FastAPI, Form, Depends
from backend.app.models import User
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware
from backend.lifespan import keiser_lifespan
from passlib.hash import bcrypt
from tortoise.exceptions import IntegrityError

app = FastAPI(lifespan=keiser_lifespan)

origins = [
    "http://localhost:5173",  # The URL where your React app is running
    # You can add other origins here, like production domains
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

class CSRFToken:
    def __init__(self, session_id, ttl=3600):
        self.session_id = session_id
        self.ttl = 3600
    
    def generate_csrf():
        return f"sdfjkwel;fkjlkwejf{random.randint(1000)}"
    
    def verifty_csrf():
        pass

import json
import uuid
from datetime import datetime, timezone

class Session:
    def __init__(self, sid: str, data: dict):
        self.id = sid
        self._data = data

    @property
    def user_id(self):
        return self._data.get("user_id")

    @property
    def csrf_tokens(self):
        return self._data.setdefault("csrf_tokens", [])

    def to_json(self):
        return json.dumps(self._data)

class SessionManager:
    def __init__(self, redis, ttl=604800):
        self.redis = redis
        self.ttl = ttl

    async def create_session(self, user_id=None):
        sid = "session:" + str(uuid.uuid4())
        data = {"user_id": str(user_id) if user_id else None, "created_at": datetime.now(timezone.utc).isoformat(), "csrf_tokens": []}
        await self.redis.set(sid, json.dumps(data), ex=self.ttl)
        return Session(sid, data)

    async def get_session(self, sid):
        raw = await self.redis.get(sid)
        if not raw:
            return None
        data = json.loads(raw)
        return Session(sid, data)

    async def save_session(self, session: Session):
        await self.redis.set(session.id, session.to_json(), ex=self.ttl)

    async def delete_session(self, sid):
        await self.redis.delete(sid)

async def get_current_user(session: Session):
    # user = await User.get(username=session.username)
    user = None
    return user

@app.get("/react-demo")
async def react_endpoint(request: Request, current_user = None):
    # posts = current_user.posts
    posts = []
    return JSONResponse({"hello": "My name is slim shady", "posts": posts})



templates = Jinja2Templates(directory="backend/public/html")
app.mount("/asset", StaticFiles(directory="backend/public/asset"), name="asset")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "title": "Landing", "host": "host"})

@app.get("/web3", response_class=HTMLResponse)
async def read_web3(request: Request):
    return templates.TemplateResponse("web3.html", {"request": request, "title": "Landing", "host": "host"})

@app.get("/user")
async def get_users(request: Request):
    users = await User.all()
    
    users_response = []
    for user in users:    
        users_response.append({"username": user.username})
        
    return JSONResponse(users_response)

@app.get("/signup", response_class=HTMLResponse)
async def get_signup(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@app.post("/signup")
async def post_signup(
    request: Request,
    fname = Form(...),
    lname = Form(...),
    email = Form(...),
    password = Form(...),
    password_confirmation = Form(...),
    username = Form(...),
):
    if password != password_confirmation:
        print("Invalid Password Combination")    

    try:
        user = await User.create(
            username=username,
            fname=fname,
            lname=lname,
            email=email,
            digest=bcrypt.hash(password)
        )

    except IntegrityError as e:
        print("\033[1;31mFAILED TO CREATE USER\033[0m")
        
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/redis-set-test")
async def redis_ping(request: Request):
    redis_conn = app.state.kv_store
    await redis_conn.set("user:var1:2324234", "hello world")
    return {"msg": "Key successfully set"}

@app.get("/redis-get-test")
async def redis_ping(request: Request):
    redis_conn = app.state.kv_store
    list_of_keys = await redis_conn.keys("user:var1:*")
    return {"redis_keys": list_of_keys}

@app.get("/login", response_class=HTMLResponse)
async def get_login(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# @app.post("/login")
# async def post_login(
#     request: Request,
#     email: str = Form(...),
#     password: str = Form(...)
# ):

#     user = await User.get_or_none(email=email)
#     if user is None:
#         return await JSONResponse({"error": "Incorrect email and password!"})

#     if user.verify_password(password):
#         return await JSONResponse({"success": "Login successful!"})

#     return await JSONResponse({"error": "Incorrect email and password!"})
