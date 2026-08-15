# activities endpoints
# GET /activities -> both allowed

from models import Activity, activities_schema

# GET /api/activities -> read all activities
def read_all():
    activities = Activity.query.all()
    return activities_schema.dump(activities)
