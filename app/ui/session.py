from typing import Optional


class Session:

    def __init__(self):
        self.access_token: Optional[str] = None
        self.user_id: Optional[str] = None
        self.role: Optional[str] = None
        self._name: Optional[str] = None

    @property
    def is_authenticated(self) -> bool:
        return self.access_token is not None

    @property
    def display_name(self) -> str:
        if self._name:
            return self._name
        if not self.user_id:
            return ""
        try:
            from app.database.connection import db
            if self.role == "teacher":
                t = db.teachers.find_one({"teacher_id": self.user_id})
                if t and t.get("name"):
                    self._name = t.get("name")
                    return self._name
            elif self.role == "student":
                s = db.students.find_one({"student_id": self.user_id})
                if s and s.get("name"):
                    self._name = s.get("name")
                    return self._name
            elif self.role == "admin":
                return "Administrator"
        except Exception:
            pass
        return self.user_id

    def login(
        self,
        access_token: str,
        user_id: str,
        role: str,
        name: Optional[str] = None
    ):
        self.access_token = access_token
        self.user_id = user_id
        self.role = role
        self._name = name

    def logout(self):
        self.access_token = None
        self.user_id = None
        self.role = None
        self._name = None

    def get_auth_headers(self) -> dict:
        if not self.access_token:
            return {}

        return {
            "Authorization": f"Bearer {self.access_token}"
        }


session = Session()