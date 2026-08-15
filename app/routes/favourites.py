# favourite activities endpoints
# POST /profiles/{email}/activities -> user for their own profile, admin for all profiles
# DELETE /profiles/{email}/activities -> user for their own profile, admin for all profiles

from flask import abort, make_response, request
from config import db
from models import Profile, Activity, activities_schema
from routes.auth import get_current_user, own_email_or_admin

# POST /profiles/{email}/activities
def add_activity(email, activity):
    current_user = get_current_user()
    own_email_or_admin(current_user, email)
    # find profile
    profile = Profile.query.filter(Profile.email == email).one_or_none()
    if profile is None:
        abort(404, f"Profile with email {email} not found")

    # get activity id from request body
    activity_id = activity.get("activity_id")

    # check if activity exists
    existing_activity = Activity.query.filter(Activity.activity_id == activity_id).one_or_none()

    # abort if activity does not exist
    if existing_activity is None:
        abort(404, f"Activity with id {activity_id} not found")

    # abort if already favourited
    if existing_activity in profile.favourite_activities:
        abort(409, "Activity already in favourites")

    # add relationship (SQLAlchemy handles join) and commit to db
    profile.favourite_activities.append(existing_activity)
    db.session.commit()

    # return 201 response
    return make_response(
        f"Activity {activity_id} added to favourites for {email}", 201
    )

# DELETE /profiles/{email}/activities
def remove_activity(email):
    current_user = get_current_user()
    own_email_or_admin(current_user, email)

    # get activity id from request body
    activity = request.get_json()
    if not activity or "activity_id" not in activity:
        abort(400, "activity_id is required")

    # extract activity id
    activity_id = activity["activity_id"]

    # find profile
    profile = Profile.query.filter(Profile.email == email).one_or_none()
    if profile is None:
        abort(404, f"Profile with email {email} not found")

    # abort if favourite activities empty
    if not profile.favourite_activities:
        abort(404, "No favourite activities to remove")

    # find activity
    activity = Activity.query.filter(
        Activity.activity_id == activity_id).one_or_none()

    if activity is None:
        abort(404, f"Activity with id {activity_id} not found")

    # check if activity is in favourites
    if activity not in profile.favourite_activities:
        abort(404, "Activity not in user's favourites")

    # remove relationship (SQLAlchemy updates join table)
    profile.favourite_activities.remove(activity)
    db.session.commit()

    # return 204 response
    return make_response(f"Favourite activity removed for {email}", 200)

# list users favourite activities -> GET /profiles/{email}/activities
def read_favourites(email):
    current_user = get_current_user()
    own_email_or_admin(current_user, email)

    profile = Profile.query.filter(Profile.email == email).one_or_none()
    if profile is None:
        abort(404, f"Profile with email {email} not found")

    return activities_schema.dump(profile.favourite_activities), 200