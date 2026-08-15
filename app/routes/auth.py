# user authentication/role checking when logging in
# existing api:
# https://web.socem.plymouth.ac.uk/COMP2001/auth/api/users
# existing accounts:
# grace@plymouth.ac.uk ISAD123!
# tim@plymouth.ac.uk COMP2001!
# ada@plymouth.ac.uk insecurePassword

# external API -> authentication via email and password
# DB -> authorisation via role and permissions

# verify credentials -> find user in Profiles -> return user obj -> provide permissions

import requests
from flask import request, abort
from models import Profile
from config import app
import jwt
from datetime import datetime, timedelta, timezone

api = "https://web.socem.plymouth.ac.uk/COMP2001/auth/api/users" # connect external api

secret_key = "IJRuM6KIVnYDyjRF3gASElcVLXKHTkwj"  # secret key for JWT encoding/decoding (wouldn't be here in actual production)

# authenticate user by comparing email and password
def authenticate_user(email, password):
    response = requests.post(
        api,
        json={
            "email": email,
            "password": password
        }
    )

    if response.status_code != 200:
        abort(502, "External authentication service error")

    body = response.text.strip() # parse the body 

    if "True" in body: # api returns ["Verified", "True/False"], so if true -> verified
        return True

    abort(401, "Invalid email or password")

# login via external api to get JWT token to authenticate the user's identity
# key is issued even if user is not registered locally yet
# https://circleci.com/blog/authentication-decorators-flask/
def login():
    body = request.get_json() # user input 

    if not body or not body.get("email") or not body.get("password"):
        abort(401, "Email and password required")

    email = body["email"]
    password = body["password"]

    # authenticate via external api
    authenticate_user(email, password)

    now = datetime.now(timezone.utc) # get current time from user's timezone

    # generate JWT token containing user's identity
    payload = {
        "sub": email, # subject (user identifier)
        "iat": now, # time token is issued at
        "exp": now + timedelta(minutes=60) # token expires in 60 min
    }

    # encode token using secret key stored in config.py and HS256 algorithm
    token = jwt.encode(payload, secret_key, algorithm="HS256")

    # return the JWT token for further endpoint authorisation
    return {"token": token}, 200

# extract user information from header via JWT token 
# https://stackoverflow.com/questions/50284841/how-to-extract-token-string-from-bearer-token

def get_current_user():
    auth_header = request.headers.get("Authorization") # get auth header

    if not auth_header or not auth_header.startswith("Bearer "): # check for Bearer in header
        abort(401, "Missing or invalid Authorization header")

    token = auth_header.split(" ")[1] # extract token from header

    try:
        # decode JWT using token from header
        decoded = jwt.decode(
            token,
            secret_key,
            algorithms=["HS256"]
        )
    except jwt.ExpiredSignatureError:
        abort(401, "Token expired")
    except jwt.InvalidTokenError:
        abort(401, "Invalid token")

    profile = Profile.query.get(decoded["sub"]) # get subject (user identifier -> email)
    if not profile:
        abort(403, "User not found")

    return profile

# role check used for end points

# is either admin (can edit anyone) or can edit the profile associated with their email (own profile)
def own_email_or_admin(current_user, email):
    if current_user.role == "Admin":
        return True

    if current_user.email == email:
        return True

    abort(403, "User not registered")

# only admin access
def is_admin(current_user):
    if current_user.role != "Admin":
        abort(403, "Admin access required")
