# pyodbc connection
# python classes that represent DB tables
# allows to modify data via api requests
# also includes schema

from config import db, ma

# association table for favourite activity relationship
# lets sqlalchemy know what join table to build before linking the relationships

favourite_activity_table = db.Table(
    "FavouriteActivity",
    db.Column(
        "email",
        db.String(30),
        db.ForeignKey("CW2.Profile.email", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "activity_id",
        db.Integer,
        db.ForeignKey("CW2.Activity.activity_id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema="CW2",
)


# Activity table

"""
SQL implementation:

CREATE TABLE CW2.Activity (
    activity_id INT IDENTITY(1,1) PRIMARY KEY,
    activity VARCHAR(30) NOT NULL UNIQUE
);
GO

"""

class Activity(db.Model):
    __tablename__ = "Activity"
    __table_args__ = {'schema': 'CW2'}

    activity_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    activity = db.Column(db.String(30), unique=True, nullable=False)

    # reverse defining relationship: many activities -> user
    profiles = db.relationship(
        "Profile",
        secondary=favourite_activity_table,
        back_populates="favourite_activities"
    )

# Profile table

"""
SQL implementation:

CREATE TABLE CW2.Profile (
    email VARCHAR(30) NOT NULL,
    username VARCHAR(30) NOT NULL,
    about_me VARCHAR(MAX) NULL,
    location VARCHAR(50) NULL,
    dob DATE NULL,
    language VARCHAR(30) NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(5) NOT NULL DEFAULT 'User',
    CHECK (role IN ('Admin', 'User')),
    PRIMARY KEY (email)
);
GO

"""

class Profile(db.Model):
    __tablename__ = "Profile"
    __table_args__ = (db.CheckConstraint("role IN ('Admin', 'User')"), {'schema': 'CW2'})

    email = db.Column(db.String(30), primary_key=True, unique=True)
    username = db.Column(db.String(30), nullable=False)
    about_me = db.Column(db.String, nullable=True)
    location = db.Column(db.String(50), nullable=True)
    dob = db.Column(db.Date, nullable=True)
    language = db.Column(db.String(30), nullable=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(5),nullable=False, default='User')
    
    # defining relationship: user -> many activities
    favourite_activities = db.relationship( # define relationship to other table in the db via join
        "Activity", # target model
        secondary=favourite_activity_table, # table where the relationship is stored
        back_populates="profiles" # sync/update each other
    )

# Marshmallow schemas

class ActivitySchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Activity
        load_instance = True
        sqla_session = db.session

class ProfileSchema(ma.SQLAlchemyAutoSchema):
    favourite_activities = ma.Nested( # nested -> contains other objects
        "ActivitySchema", # take each activity from activityschema
        many=True, # multiple activities
        only=("activity_id", "activity") # include only those tables ! crucial for preventing profile data leakage
    )

    class Meta:
        model = Profile
        load_instance = True
        sqla_session = db.session
        include_relationships = True
        exclude = ("password",) # exclude password from schema dump in returning body
    
profile_schema = ProfileSchema() # handling single records
profiles_schema = ProfileSchema(many=True) # handling multiple records

activity_schema = ActivitySchema()
activities_schema = ActivitySchema(many=True)