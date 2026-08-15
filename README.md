
# COMP2001 CW2: Trail App Microservice

## Microservice

This repository contains the Profile Service for the Trail Application, which handles CRUD operations for the user’s
- profile information and preferences
- favourite activities
- statistics and saved trails

## Authentication and Authorisation

To use the endpoints, authentication and authorisation is implemented.

A JWT token gets issued by using the /login endpoint by logging in via the external API to confirm the user’s identity.

The user can register using the POST /profiles endpoint and providing their username in the JSON body.

After that, every endpoint checks the user’s locally stored role to decide on what endpoint access to authorise.

## Endpoints

HTTP requests are handled by Flask. \
All endpoints can be viewed in the Swagger UI under /api/ui. \
Below are listed all available endpoints. \
The user can use the endpoints with their email only, while admin can use them using any user’s email.

### Authentication endpoints:
POST /login

### Profile endpoints:
GET /profiles -> combines all user’s data including favourite activities \
GET /profiles/{email} \
POST /profiles \
PUT /profiles/{email} \
DELETE /profiles/{email}

### Activities endpoints:
GET /activities

### Favourite activities endpoints:
POST /profiles/{email}/activities \
DELETE /profiles/{email}/activities

## Tech stack

- Python (Flask, Connexion, Swagger)
- Microsoft SQL Server (provided by the University)
- External Auth API (provided by the University)
- Docker

## System Architecture

This Microservice forms part of the Trail Application system and interacts with:

- Local Database (internal)
- Authentication API (external)
- Trail service (internal, represented using dummy data)
- Statistics service (internal, represented using dummy data)

## Database Design

All database objects are created under the CW2 schema on the University SQL Server.

### Implemented tables
- Profile
- Activity
- FavouriteActivity

SQLAlchemy uses ORM to represent the tables and relationships through implementation via Python, whereas Marshmallow handles how data is passed in and passed out using JSON.

Sample data is included for demonstration purposes and can be inserted into the database running the build_database.py file.

## Run the microservice

### 1. Pull the docker image from the Dockerhub

docker pull sphsny/profile-service

### 2. Run the container

docker run -p 8000:8000 sphsny/profile-service
