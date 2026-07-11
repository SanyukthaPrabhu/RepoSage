import os
import urllib.parse
import requests
import jwt
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext

from backend.database.db import SessionLocal
from backend.database.models import User
from backend.config.settings import (
    SESSION_SECRET_KEY,
    GITHUB_CLIENT_ID,
    GITHUB_CLIENT_SECRET,
    GITHUB_REDIRECT_URI,
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
    GOOGLE_REDIRECT_URI
)

router = APIRouter()

# Password hashing configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Pydantic schemas for auth
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=1)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SESSION_SECRET_KEY, algorithm="HS256")

# 1. Local Registration
@router.post("/register")
def register_user(request: RegisterRequest, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email is already registered.")

    hashed_pw = get_password_hash(request.password)
    new_user = User(email=request.email, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully."}

# 2. Local Login
@router.post("/login")
def login_user(req_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req_data.email).first()
    if not user or not verify_password(req_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid email or password.")

    # Create JWT
    token_data = {"sub": str(user.id), "email": user.email, "provider": "local"}
    access_token = create_access_token(token_data)

    # Store token and profile inside secure HttpOnly session cookie
    request.session["jwt_token"] = access_token
    request.session["user_profile"] = {
        "id": user.id,
        "email": user.email,
        "provider": "local"
    }

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"email": user.email, "id": user.id}
    }

# 3. GitHub OAuth Login Redirect
@router.get("/github/login")
def github_login():
    if not GITHUB_CLIENT_ID:
        raise HTTPException(status_code=500, detail="GITHUB_CLIENT_ID environment variable not set.")
    
    # Standard OAuth query parameters
    params = {
        "client_id": GITHUB_CLIENT_ID,
        "redirect_uri": GITHUB_REDIRECT_URI,
        "scope": "public_repo",
        "state": os.urandom(16).hex()
    }
    
    auth_url = f"https://github.com/login/oauth/authorize?{urllib.parse.urlencode(params)}"
    return RedirectResponse(auth_url)

# 4. GitHub OAuth Callback
@router.get("/github/callback")
def github_callback(request: Request, code: str = None, error: str = None):
    if error:
        raise HTTPException(status_code=400, detail=f"GitHub OAuth error: {error}")
    if not code:
        raise HTTPException(status_code=400, detail="Callback missing authorization code.")

    # Exchange Authorization Code for Access Token
    token_url = "https://github.com/login/oauth/access_token"
    headers = {"Accept": "application/json"}
    payload = {
        "client_id": GITHUB_CLIENT_ID,
        "client_secret": GITHUB_CLIENT_SECRET,
        "code": code,
        "redirect_uri": GITHUB_REDIRECT_URI
    }

    token_response = requests.post(token_url, json=payload, headers=headers)
    if token_response.status_code != 200:
        raise HTTPException(status_code=500, detail="Failed to retrieve token from GitHub.")

    token_json = token_response.json()
    access_token = token_json.get("access_token")
    if not access_token:
        error_description = token_json.get("error_description", "Unknown exchange error")
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {error_description}")

    # Fetch GitHub user profile using access token
    profile_url = "https://api.github.com/user"
    profile_headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json"
    }
    profile_response = requests.get(profile_url, headers=profile_headers)
    if profile_response.status_code != 200:
        raise HTTPException(status_code=500, detail="Failed to retrieve profile from GitHub.")

    profile_data = profile_response.json()

    # Store OAuth token + profile in session cookie
    request.session["github_access_token"] = access_token
    request.session["user_profile"] = {
        "id": profile_data.get("id"),
        "email": profile_data.get("email") or profile_data.get("login"),
        "name": profile_data.get("name") or profile_data.get("login"),
        "provider": "github"
    }

    # Redirect user back to React frontend Dashboard
    return RedirectResponse("http://localhost:5173")

# 5. Fetch GitHub Repositories for Selection
@router.get("/github/repos")
def get_github_repositories(request: Request):
    access_token = request.session.get("github_access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="User is not authenticated with GitHub. Please log in.")

    # Call GitHub repos endpoint
    repos_url = "https://api.github.com/user/repos?per_page=100&sort=updated"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json"
    }
    response = requests.get(repos_url, headers=headers)
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail="Failed to retrieve repositories from GitHub API.")

    raw_repos = response.json()
    
    # Filter and format response keys
    formatted_repos = []
    for r in raw_repos:
        formatted_repos.append({
            "name": r.get("name"),
            "full_name": r.get("full_name"),
            "private": r.get("private"),
            "updated_at": r.get("updated_at"),
            "html_url": r.get("html_url"),
            "description": r.get("description")
        })

    return formatted_repos

# 6. Check Current Session Profile status
@router.get("/me")
def check_session_profile(request: Request):
    user_profile = request.session.get("user_profile")
    if not user_profile:
        return {"authenticated": False}

    # Verify JWT token signature if local user
    if user_profile.get("provider") == "local":
        token = request.session.get("jwt_token")
        if not token:
            return {"authenticated": False}
        try:
            jwt.decode(token, SESSION_SECRET_KEY, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            request.session.clear()
            return {"authenticated": False}
        except jwt.InvalidTokenError:
            request.session.clear()
            return {"authenticated": False}

    return {
        "authenticated": True,
        "user": user_profile
    }

# 7. Logout and Clear Session Cookie
@router.post("/logout")
def logout_user(request: Request):
    request.session.clear()
    return {"message": "Successfully logged out."}


# 8. Google OAuth Login Redirect
@router.get("/google/login")
def google_login():
    """
    Redirects the user to Google's OAuth 2.0 authorization page.
    The 'scope' requests openid, email, and profile data.
    """
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=500, detail="GOOGLE_CLIENT_ID environment variable not set.")

    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "select_account"
    }

    auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urllib.parse.urlencode(params)}"
    return RedirectResponse(auth_url)


# 9. Google OAuth Callback — Code Exchange → Token → User Profile → Session
@router.get("/google/callback")
def google_callback(request: Request, code: str = None, error: str = None):
    """
    Google redirects here after the user grants consent.
    Steps:
      1. Exchange authorization code for access token.
      2. Call Google userinfo endpoint to retrieve user profile.
      3. Store profile in session cookie.
      4. Redirect back to the React frontend.
    """
    if error:
        raise HTTPException(status_code=400, detail=f"Google OAuth error: {error}")
    if not code:
        raise HTTPException(status_code=400, detail="Callback missing authorization code.")

    # Step 1: Exchange the authorization code for tokens
    token_url = "https://oauth2.googleapis.com/token"
    token_payload = {
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "code": code,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code"
    }

    token_response = requests.post(token_url, data=token_payload)
    if token_response.status_code != 200:
        raise HTTPException(status_code=500, detail="Failed to retrieve token from Google.")

    token_json = token_response.json()
    access_token = token_json.get("access_token")
    if not access_token:
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {token_json.get('error_description', 'Unknown error')}")

    # Step 2: Fetch the authenticated user's profile from Google
    userinfo_url = "https://www.googleapis.com/oauth2/v3/userinfo"
    headers = {"Authorization": f"Bearer {access_token}"}
    profile_response = requests.get(userinfo_url, headers=headers)

    if profile_response.status_code != 200:
        raise HTTPException(status_code=500, detail="Failed to retrieve profile from Google.")

    profile_data = profile_response.json()

    # Step 3: Store profile in the secure HttpOnly session cookie
    request.session["user_profile"] = {
        "id": profile_data.get("sub"),        # Google's unique user ID
        "email": profile_data.get("email"),
        "name": profile_data.get("name"),
        "avatar": profile_data.get("picture"),
        "provider": "google"
    }

    # Step 4: Redirect back to the React frontend
    return RedirectResponse("http://localhost:5173")
