# profile endpoints
# GET /profiles -> admin only
# GET /profiles/{email} -> user for their own profile, admin for all profiles
# POST /profiles -> anyone (creates profile, no prior role)
# PUT /profiles/{email} -> user for their own profile, admin for all profiles
# DELETE /profiles/{email} -> user for their own profile, admin for all profiles

# check role in profile table and permit/deny action

from flask import abort, make_response, session, request
import jwt
import secrets
from models import Profile, profile_schema, profiles_schema
from config import db
from routes.auth import authenticate_user, get_current_user, is_admin, own_email_or_admin, secret_key
from werkzeug.security import generate_password_hash

# GET /api/profiles -> query the DB for all records in profile table
# admin access required

def read_all():
    current_user = get_current_user() # get current user
    is_admin(current_user) # check if current user is admin

    profiles = Profile.query.all() # get all profiles
    return profiles_schema.dump(profiles) # .dump() -> convert python obj into json data that is sent back to api request

# GET /api/profiles/{email}
# works only if email matches (for own profile)

def read_one(email):
    current_user = get_current_user()
    own_email_or_admin(current_user, email)

    profile = Profile.query.filter(Profile.email == email).one_or_none()
    if not profile:
        abort(404, f"Profile with email {email} not found")

    # serialise data
    profile_data = profile_schema.dump(profile)

    # add mock data
    # statistics (completed trails)
    profile_data["stats"] = {
        "weekly": 4,
        "monthly": 8,
        "yearly": 40
    }

    # saved trails
    profile_data["saved_trails"] = [
    {
        "trail_id": "t1",
        "name": "Trail 1",
        "difficulty": "moderate",
        "distance": 6,
    },
    {
        "trail_id": "t2",
        "name": "Trail 2",
        "distance": 12,
        "difficulty": "hard"
    }
    ]

    return profile_data, 200

# POST /api/profiles
# anyone (doesn't require existing profile)
# after external authentication
# doesn't need password as the user has authenticated with their email + password
# and uses the JWT token + user role for further endpoint access

def create():
    # request JSON body
    profile = request.get_json()
    if not profile:
        abort(400, "JSON body required")

    # get username from body
    username = profile.get("username")
    if not username:
        abort(400, "Username required")

    # extract JWT from auth header
    auth = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        abort(401, "Missing token")
    token = auth.split(" ", 1)[1] # split at space to get token part

    # decode token to get email
    try:
        payload = jwt.decode(token, secret_key, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        abort(401, "Token expired")
    except jwt.InvalidTokenError:
        abort(401, "Invalid token")

    email = payload["sub"] # get email from the subject field in the payload

    # check if profile already registered
    if Profile.query.get(email):
        abort(409, "Profile already exists")

    # generate a local safe password
    local_password = secrets.token_urlsafe(32) # generate a secure random password for local storage
    hashed_password = generate_password_hash(local_password) # hash the password that is stored locally

    # create new profile using email, username, password and default role user
    new_profile = Profile(
        email=email,
        username=username,
        password=hashed_password,
        role="User"
    )

    # store new profile in db
    db.session.add(new_profile)
    db.session.commit()

    # return created profile to the user (without password)
    return profile_schema.dump(new_profile), 201

# PATCH /api/profiles/{email}
# works only if email matches (for own profile)
# user cannot update PK

def update(email, profile):
    current_user = get_current_user()
    own_email_or_admin(current_user, email)

    existing_profile = Profile.query.get(email) # check if profile exists
    if not existing_profile:
        abort(404) # profile not found
    
    # allow for partial updates using if statements
    if "username" in profile:
        existing_profile.username = profile["username"]
    if "about_me" in profile:
        existing_profile.about_me = profile["about_me"]
    if "location" in profile:
        existing_profile.location = profile["location"]
    if "dob" in profile:
        existing_profile.dob = profile["dob"]
    if "language" in profile:
        existing_profile.language = profile["language"]
    if "password" in profile:
        existing_profile.password = generate_password_hash(profile["password"]) # hash password when storing locally

    db.session.commit()
    return profile_schema.dump(existing_profile), 200

# DELETE /api/profiles/{email}
# works only if email matches (for own profile)

def delete(email):
    current_user = get_current_user()
    own_email_or_admin(current_user, email)

    existing_profile = Profile.query.get(email) # check if email exists
    if not existing_profile:
        abort(404) # profile not found

    db.session.delete(existing_profile)
    db.session.commit()

    return make_response(f"{email} deleted", 200)

# reference: COMP2001: Connect to SQL using pyodbc and SQLAlchemy