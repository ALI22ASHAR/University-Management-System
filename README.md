# 🎓 University Management System (UMS)

A full-featured, modern, and production-grade **University Management System** built with **FastAPI**, **NiceGUI**, and **MongoDB**. The platform provides three dedicated role-based portals for **Students**, **Teachers**, and **Administrators** with real-time reactive UI, automated academic workflows, fee management, datesheets, and daily attendance tracking.

---

## 📸 Application Previews & Screenshots

### 🏠 1. Modern Portal Selection Screen
The unified entry point providing dedicated, role-restricted login gateways for Faculty Teachers, Students, and Administrators with responsive glassmorphism aesthetic cards.

<p align="center">
  <img src="./uipics/home_portal_selection.png" alt="Unified Portal Selection" width="100%">
</p>

---

### 👨‍🏫 2. Teacher Portal Dashboard
Personalized instructor interface showing active course statistics, enrolled student counts, assigned course offerings, and quick action management tools.

<p align="center">
  <img src="./uipics/teacher_dashboard.png" alt="Teacher Portal Dashboard" width="100%">
</p>

---

### 🎓 3. Student Portal Dashboard
Real-time student dashboard displaying Cumulative CGPA, Semester GPA, assigned faculty advisor, campus broadcast announcements, critical low-attendance (<75%) warning banners, and circular progress attendance gauges.

<p align="center">
  <img src="./uipics/student_dashboard.png" alt="Student Portal Dashboard" width="100%">
</p>

---

### 🔑 4. Admin Daily Attendance Operations & Audit Register
Campus-wide daily attendance monitoring system with session-level analytics, offering/date filtering, session attendance rates, and student-by-student inspection modals.

<p align="center">
  <img src="./uipics/admin_daily_attendance.png" alt="Admin Daily Attendance Operations" width="100%">
</p>

---

## 🌟 Portals & Feature Highlights

### 🎓 1. Student Portal
* **Personalized Dashboard**: Dynamic welcome header displaying student name (e.g. *Welcome back, Ali Raza*), cumulative CGPA, latest semester GPA, and assigned faculty advisor.
* **Campus Broadcast Announcements**: Real-time broadcast noticeboard alerts posted by the administration.
* **Attendance Ring Gauges & Alerts**: Circular progress meters displaying real-time attendance rate per course offering with prominent **red alerts** if attendance falls below the mandatory 75% threshold.
* **Course Registration**:
  * Filter by Department, available Courses, and Sections.
  * Real-time timetable collision detection and schedule conflict alerts.
  * Direct submission to the student's assigned Advisor with live status tracking.
* **Tuition Fee Challans & Bank Slip Upload**:
  * View and print official **3-Part Bank Challan Vouchers** (Student, Bank, and Treasury copies) with categorized fee breakdowns.
  * **Paid Voucher Scan Upload**: Submit bank transaction reference numbers, deposit dates, and attach scanned receipt slips for administrative verification.
  * Live status transitions from *Unpaid* ➔ *Slip Under Review* ➔ *Verified & Paid*.
* **Exam Datesheet & Seating Plan**: Live schedule of Midterm and Final exam dates, time slots, exam halls, and individual student seat range allocations.
* **Results & Academic History**: Detailed breakdown of assessment marks (Quizzes, Assignments, Midterms, Finals), letter grades, and semester GPA transcripts.

---

### 👨‍🏫 2. Teacher Portal
* **Instructor Dashboard**: Personalized greeting (*Welcome back, Dr. Ahmed*) with active courses count, enrolled student metrics, and broadcast alerts.
* **My Courses & Enrolled Students**: Overview of assigned course sections, student rosters, and contact details.
* **Assessment & Gradebook Management**: Create assessments, input marks with total validation, save drafts, and submit finalized result lists for administrative sign-off.
* **Grading Policy Weightage Configurator**: Customize assessment weight percentages (Quiz %, Assignment %, Midterm %, Final %) per course section with automatic 100% total validation.
* **Student Advisees & Direct Course Approvals**:
  * Review advisee course registration requests with one-click **Accept** or **Decline**.
  * **Immediate UI Pop-Out**: Accepted requests directly enroll the student and immediately clear from the pending queue.
  * **Counselor Ledger**: Document and inspect time-stamped academic advising notes and counseling history per advisee.
* **Daily Attendance Management**:
  * **Mark Daily Attendance**: Session date picker, enrolled student checklist, and "All Present" / "All Absent" quick-action shortcuts.
  * **Daily Attendance Register & History**: Day-by-day class session logs with an **"Inspect Sheet"** modal and cumulative student attendance statistics (**Good Standing**, **Warning <75%**, **Debarred <60%**).

---

### 🔑 3. Admin Portal
* **Central Executive Dashboard**:
  * Key campus metrics (Registered Teachers, Students, Courses in Catalog, Pending Approvals).
  * **Noticeboard Broadcaster**: Post announcements dynamically across Student, Teacher, or Campus-wide dashboards.
  * **Tuition & Finance Operations**: Track paid/unpaid revenue metrics and batch-generate semester invoices at configurable per-credit rates.
* **User Management**: Complete CRUD operations for Student and Teacher profiles with department and advisor assignments.
* **Course Catalog & Offerings Scheduler**: Create and manage course catalog entries, assign instructors, set classroom allocations, and configure timetable slots.
* **Admin Approvals Queue**:
  * **Fee Payment Submissions**: Inspect student-submitted bank deposit slips and verify vouchers as Paid.
  * **Assessment Results**: Review and formally sign off on teacher assessment grade distributions.
* **Daily Attendance Operations & Audit**:
  * Campus-wide attendance metrics and live filters by Course Offering and Session Date.
  * Class-by-class audit log with individual student check-in inspection modals.
* **Attendance Compliance Monitor**: Automated defaulter identification for students falling below 75% attendance with warning dispatch triggers.
* **Exam Datesheet Scheduler**: Schedule official midterm and final examination slots, classroom/hall allocations, and student seating plans.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Backend Framework** | [FastAPI](https://fastapi.tiangolo.com/) (Python 3.10+) |
| **Frontend & UI** | [NiceGUI](https://nicegui.io/) (Vue 3, Quasar Framework, Tailwind CSS) |
| **Database** | [MongoDB](https://www.mongodb.com/) via [PyMongo](https://pymongo.readthedocs.io/) |
| **Authentication & Security** | JWT (JSON Web Tokens via `python-jose`) & Password Hashing (`passlib[bcrypt]`) |
| **Data Validation** | [Pydantic v2](https://docs.pydantic.dev/) |
| **Typography & Theme** | Google Fonts (*Outfit*), Dark-mode sidebar & glassmorphism components |

---

## 📁 Project Structure

```
university-management-system/
├── docs/
│   └── screenshots/       # Application UI screenshots for documentation
├── app/
│   ├── auth/              # Authentication routes, services, security & JWT handlers
│   ├── teacher/           # Teacher data models, schemas, and repositories
│   ├── student/           # Student data models, schemas, and repositories
│   ├── course/            # Course catalog models and services
│   ├── offering/          # Course offering models and repository
│   ├── enrollment/        # Enrollment services and schema validation
│   ├── assessment/        # Assessment definitions and marks repositories
│   ├── grading/           # Grading policies, GPA/CGPA calculations, and weighted scores
│   ├── database/          # MongoDB connection and database seed script
│   ├── config/            # Environment settings and configuration
│   ├── ui/                # Session manager, shared layout, header, and sidebar navigation
│   ├── pages/             # All NiceGUI web application pages:
│   │   ├── home.py                        # Landing page with role-selection cards
│   │   ├── login.py                       # Role-enforced authentication screen
│   │   ├── profile.py                     # User profile view & password update
│   │   ├── student_dashboard.py           # Student home, attendance gauges & notices
│   │   ├── student_course_registration.py # Course registration & conflict detection
│   │   ├── student_fees.py                # 3-part bank voucher & slip scan upload
│   │   ├── student_datesheet.py           # Student exam schedule & seating plan
│   │   ├── student_results.py             # Grades and semester results
│   │   ├── student_result_detail.py       # Detailed assessment breakdown
│   │   ├── academic_history.py            # GPA transcripts & academic ledger
│   │   ├── teacher_dashboard.py           # Teacher home & course metrics
│   │   ├── teacher_courses.py             # Assigned course offerings
│   │   ├── teacher_course.py              # Course details & grading weight configurator
│   │   ├── teacher_students.py            # Enrolled student rosters
│   │   ├── teacher_assessments.py         # Assessment list & marks management
│   │   ├── teacher_mark_sheet.py          # Interactive marks entry sheet
│   │   ├── teacher_results.py             # Course results & submission to admin
│   │   ├── teacher_advisees.py            # Advisee approvals & counseling notes
│   │   ├── teacher_attendance.py          # Daily attendance checklist & history log
│   │   ├── admin_dashboard.py             # Admin overview, broadcaster & fee generator
│   │   ├── admin_users.py                 # Teacher & student user management
│   │   ├── admin_courses.py               # Course catalog management
│   │   ├── admin_offerings.py             # Course offerings scheduler
│   │   ├── admin_approvals.py             # Fee slips & assessment results queue
│   │   ├── admin_attendance.py            # Campus-wide daily attendance audit log
│   │   ├── admin_compliance.py            # Attendance defaulters compliance monitor
│   │   └── admin_datesheet.py             # Exam datesheet & seat plan scheduler
│   └── main.py            # FastAPI + NiceGUI application entry point
├── .env.example           # Environment variables template
├── credentials.md         # Credentials guide and default test user list
├── requirements.txt       # Python package dependencies
└── README.md              # Project documentation
```

---

## 🚀 Getting Started

### 1. Prerequisites
* **Python 3.10+** installed on your system.
* **MongoDB** running locally on `mongodb://localhost:27017` (or a remote MongoDB Atlas URI).

### 2. Installation & Setup

1. **Clone the repository and navigate into the directory**:
   ```bash
   git clone <repository-url>
   cd university-management-system
   ```

2. **Create and activate a Python virtual environment**:
   ```bash
   # Windows
   python -m venv .venv
   .venv\Scripts\activate

   # macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Environment Variables**:
   Create a `.env` file in the project root (or copy `.env.example`):
   ```bash
   cp .env.example .env
   ```
   *Example `.env` configuration:*
   ```env
   APP_NAME="University Management System"
   APP_VERSION="1.0.0"
   MONGO_URI="mongodb://localhost:27017"
   DATABASE_NAME="university_db"
   JWT_SECRET_KEY="your-super-secret-jwt-key-here"
   JWT_ALGORITHM="HS256"
   ACCESS_TOKEN_EXPIRE_MINUTES=60
   ```

5. **Seed the Database with Initial Data**:
   Populate users, courses, offerings, exam datesheets, and test records:
   ```bash
   python -m app.database.seed
   ```

6. **Run the Application**:
   ```bash
   python -m app.main
   ```
   Open your browser and navigate to **`http://127.0.0.1:8000`**.

---

## 👥 Default Test Credentials

Use these seeded accounts to log in to the respective portals:

### 🔑 Administrator Portal
| User ID | Full Name | Password | Role |
| :--- | :--- | :--- | :--- |
| **`admin`** | Administrator | `Admin123456` | Admin |

### 👨‍🏫 Teacher Portal
| User ID | Full Name | Email | Password | Department |
| :--- | :--- | :--- | :--- | :--- |
| **`T001`** | Dr. Ahmed | `ahmed@example.com` | `Ahmed123456` | Computer Science |
| **`T002`** | Dr. Sarah | `sarah@university.edu` | `Teacher123456` | Computer Science |
| **`T003`** | Ali Ashar | `aliasharshafique@edu.pk` | `Teacher123456` | Computer Science |

### 🎓 Student Portal
| User ID | Full Name | Email | Password | Assigned Advisor |
| :--- | :--- | :--- | :--- | :--- |
| **`S001`** | Ali Raza | `ali.raza@university.edu` | `Student123456` | Dr. Ahmed (`T001`) |
| **`S002`** | Usman | `usman@university.edu` | `StudentNew123` | Dr. Ahmed (`T001`) |
| **`S003`** | Shan | `shan@university.edu` | `Student123456` | Dr. Sarah (`T002`) |
| **`S004`** | John Doe | `john@university.edu` | `Student123456` | Dr. Sarah (`T002`) |

---

## 🛡️ License

This project is open source and available under the **MIT License**.