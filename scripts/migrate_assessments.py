import sys
from pathlib import Path
from uuid import uuid4
from datetime import datetime

# Add the project root directory to the python path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.database.connection import db


assessments = list(
    db.assessments.find()
)

updated = 0

for assessment in assessments:

    update = {}

    if "assessment_id" not in assessment:

        update["assessment_id"] = (
            f"ASM-{uuid4().hex[:8].upper()}"
        )

    if "status" not in assessment:

        update["status"] = "draft"

    if "created_at" not in assessment:

        update["created_at"] = datetime.utcnow()

    if update:

        db.assessments.update_one(
            {
                "_id": assessment["_id"]
            },
            {
                "$set": update
            }
        )

        updated += 1

print(f"{updated} assessments migrated.")