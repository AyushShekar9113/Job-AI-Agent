from pymongo import MongoClient
import sys
from bson import ObjectId

try:
    client = MongoClient("mongodb://localhost:27017")
    db = client.job_assistant
    email = "ayushgowda952@gmail.com"

    print(f"Checking for user: {email}")
    user = db.users.find_one({"email": email})
    if not user:
        print("User not found!")
        sys.exit(1)

    print(f"User found: {user['_id']} (type: {type(user['_id'])})")
    user_id_str = str(user["_id"])
    print(f"User ID string conversion: {user_id_str}")

    resume = db.resumes.find_one({"user_id": user_id_str})
    print(f"Resume search by string user_id: {'Found' if resume else 'Not Found'}")

    if not resume:
        # Try ObjectId
        resume_oid = db.resumes.find_one({"user_id": user["_id"]})
        print(f"Resume search by ObjectId user_id: {'Found' if resume_oid else 'Not Found'}")
        
        # Check all resumes
        print("Listing all resumes (limit 5):")
        for r in db.resumes.find().limit(5):
             print(f" - Resume ID: {r.get('_id')}, user_id: {r.get('user_id')} (type: {type(r.get('user_id'))})")

except Exception as e:
    print(f"Error: {e}")
