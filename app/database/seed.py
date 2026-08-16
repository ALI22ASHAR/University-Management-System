from app.database.connection import db
from app.auth.security import hash_password


def create_test_teacher():

    existing_teacher = db.teachers.find_one({
        "teacher_id": "T001"
    })

    if existing_teacher:

        print("T001 already exists.")

        return


    teacher = {
        "teacher_id": "T001",
        "name": "Dr. Ahmed",
        "email": "ahmed@example.com",
        "department": "Computer Science",
        "password_hash": hash_password(
            "Ahmed123456"
        )
    }


    db.teachers.insert_one(teacher)


    print("Teacher created successfully.")
    print("Teacher ID: T001")
    print("Password: Ahmed123456")


def create_test_admin():
    existing_admin = db.admins.find_one({
        "admin_id": "admin"
    })

    if existing_admin:
        print("Admin already exists.")
        return

    admin = {
        "admin_id": "admin",
        "name": "System Admin",
        "email": "admin@university.edu",
        "password_hash": hash_password(
            "Admin123456"
        )
    }

    db.admins.insert_one(admin)

    print("Admin created successfully.")
    print("Admin ID: admin")
    print("Password: Admin123456")


if __name__ == "__main__":
    create_test_teacher()
    create_test_admin()