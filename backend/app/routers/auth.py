# /auth/signup	POST	Accepts email/password, creates user, sets session cookie (HTTPOnly, Secure in prod).
# /auth/login	POST	Validates credentials, creates session, sets cookie.
# /auth/logout	POST	Requires valid session, deletes session from Redis, clears cookie.
# /auth/me	GET	Returns current user info (protected).
# /auth/change-password	POST	Requires valid CSRF token + old/new passwords; updates hash and invalidates other sessions.

from fastapi import APIRouter, Form
from starlette.requests import Request
from starlette.responses import JSONResponse

from passlib.hash import bcrypt
from tortoise.exceptions import IntegrityError

from backend.app.models import User
from backend.config import app

router = APIRouter(
    prefix="/auth",       # All endpoints start with /users
    tags=["auth"],        # Shown in Swagger UI
)

@router.post("/signup")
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
        
    return {"msg": "TODO"}

@router.get("/redis-set-test")
async def redis_ping(request: Request):
    redis_conn = app.state.kv_store
    await redis_conn.set("user:var1:2324234", "hello world")
    return {"msg": "Key successfully set"}

@router.get("/redis-get-test")
async def redis_ping(request: Request):
    redis_conn = app.state.kv_store
    list_of_keys = await redis_conn.keys("user:var1:*")
    return {"redis_keys": list_of_keys}

@router.get("/me")
async def get_me_info(request: Request):
    return {"msg": "TODO"}

@router.get("/logout")
async def get_me_info(request: Request):
    return {"msg": "TODO"}

@router.get("/change-password")
async def get_me_info(request: Request):
    return {"msg": "TODO"}

@app.post("/login")
async def post_login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
	return {"msg": "TODO"}
