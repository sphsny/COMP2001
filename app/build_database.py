
# utility script that helps rebuild db with new structure

from config import app, db
from models import Profile, Activity

# pre defined activities (just some from the actual alltrail application)
ACTIVITIES = [
    "Hiking",
    "Camping",
    "Running",
    "Walking",
    "Scenic driving",
    "Backpacking",
]

PROFILES_ACTIVITIES = [
    {
        "email": "grace@plymouth.ac.uk",
        "username": "Grace Hopper",
        "password": "ISAD123!",
        "role": "Admin",
        "favourites": ["Hiking", "Camping"],
    },
    {
        "email": "tim@plymouth.ac.uk",
        "username": "Tim Berners-Lee",
        "password": "COMP2001!",
        "role": "User",
        "favourites": ["Running"],
    },
    {
        "email": "ada@plymouth.ac.uk",
        "username": "Ada Lovelace",
        "password": "insecurePassword",
        "role": "User",
        "favourites": ["Walking", "Scenic driving", "Backpacking"],
    },
]

with app.app_context():

    db.create_all() # create tables

    # fill values if not already existing

    for name in ACTIVITIES:
        existing = Activity.query.filter_by(activity=name).first()
        if not existing:
            db.session.add(Activity(activity=name))

    db.session.commit()

    for data in PROFILES_ACTIVITIES:
        profile = Profile.query.get(data["email"])

        if not profile:
            profile = Profile(
                email=data["email"],
                username=data["username"],
                password=data["password"],
                role=data["role"],
            )
            db.session.add(profile)

        for activity_name in data["favourites"]:
            activity = Activity.query.filter_by(activity=activity_name).first()

            # # add activity only if it exists and is not already favourited
            if activity and activity not in profile.favourite_activities:
                profile.favourite_activities.append(activity)

    db.session.commit()

# reference: COMP2001: Handling Database Relationships with SQLAlchemy and Marshmallow