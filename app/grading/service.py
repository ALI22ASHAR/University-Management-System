from fastapi import HTTPException

from app.database.connection import db
from app.marks.repository import MarksRepository


class GradingService:

    # ---------------------------------------------
    # Grade Scale
    # ---------------------------------------------

    GRADE_SCALE = [
        (85, "A", 4.00),
        (80, "A-", 3.67),
        (75, "B+", 3.33),
        (70, "B", 3.00),
        (65, "B-", 2.67),
        (60, "C+", 2.33),
        (55, "C", 2.00),
        (50, "C-", 1.67),
        (0, "F", 0.00)
    ]

    # ---------------------------------------------
    # Convert Percentage → Grade
    # ---------------------------------------------

    @staticmethod
    def calculate_grade(
        percentage: float
    ):

        for minimum, grade, points in (
            GradingService.GRADE_SCALE
        ):

            if percentage >= minimum:

                return {
                    "grade": grade,
                    "grade_point": points
                }

        return {
            "grade": "F",
            "grade_point": 0.00
        }

    # ---------------------------------------------
    # Calculate Course Result
    # ---------------------------------------------

    @staticmethod
    def calculate_course_result(
        student_id: str,
        offering_id: str
    ):

        # ---------------------------------
        # Get offering
        # ---------------------------------

        offering = db.course_offerings.find_one({
            "offering_id": offering_id
        })

        if not offering:

            raise HTTPException(
                status_code=404,
                detail="Course offering not found"
            )

        # ---------------------------------
        # Check enrollment
        # ---------------------------------

        enrollment = db.enrollments.find_one({
            "student_id": student_id,
            "offering_id": offering_id
        })

        if not enrollment:

            raise HTTPException(
                status_code=404,
                detail=(
                    "Student is not enrolled "
                    "in this course"
                )
            )

        if enrollment.get("status") == "pending_advisor":

            raise HTTPException(
                status_code=400,
                detail="Course registration is awaiting advisor approval."
            )

        # ---------------------------------
        # Get course
        # ---------------------------------

        course = db.courses.find_one({
            "course_id": offering[
                "course_id"
            ]
        })

        if not course:

            raise HTTPException(
                status_code=404,
                detail="Course not found"
            )

        # ---------------------------------
        # Get assessments
        # ---------------------------------

        assessments = list(
            db.assessments.find({
                "offering_id": offering_id
            })
        )

        if not assessments:

            raise HTTPException(
                status_code=400,
                detail=(
                    "No assessments found "
                    "for this course"
                )
            )

        # ---------------------------------
        # All assessments must be submitted
        # ---------------------------------

        for assessment in assessments:

            if assessment.get(
                "status"
            ) != "submitted":

                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Assessment "
                        f"{assessment.get('title', '')} "
                        f"is not submitted yet"
                    )
                )

        # ---------------------------------
        # Calculate total marks
        # ---------------------------------

        cat_scores = {cat: {"obtained": 0, "possible": 0} for cat in ["Quiz", "Assignment", "Midterm", "Final"]}
        total_obtained = 0
        total_possible = 0

        assessment_results = []

        for assessment in assessments:

            assessment_id = assessment[
                "assessment_id"
            ]

            total_marks = assessment[
                "total_marks"
            ]

            mark = (
                MarksRepository
                .get_by_student_and_assessment(
                    student_id,
                    assessment_id
                )
            )

            if not mark:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Marks missing for "
                        f"{assessment.get('title', '')}"
                    )
                )

            obtained = float(
                mark["obtained_marks"]
            )

            total_obtained += obtained
            total_possible += float(
                total_marks
            )

            # Accumulate category totals
            a_type = assessment.get("assessment_type", "Assignment")
            if a_type not in cat_scores:
                cat_scores[a_type] = {"obtained": 0, "possible": 0}
            cat_scores[a_type]["obtained"] += obtained
            cat_scores[a_type]["possible"] += float(total_marks)

            assessment_results.append({
                "assessment_id": assessment_id,
                "title": assessment.get(
                    "title",
                    ""
                ),
                "obtained_marks": obtained,
                "total_marks": total_marks
            })

        # ---------------------------------
        # Percentage Calculation (Applying Weightages)
        # ---------------------------------

        weightage = offering.get("weightage", {"Quiz": 15, "Assignment": 15, "Midterm": 30, "Final": 40})

        weighted_pct = 0
        used_weight = 0
        for cat, scores in cat_scores.items():
            if scores["possible"] > 0:
                cat_pct = (scores["obtained"] / scores["possible"]) * 100
                cat_weight = weightage.get(cat, 0)
                weighted_pct += (cat_pct * cat_weight) / 100
                used_weight += cat_weight

        if used_weight > 0:
            percentage = (weighted_pct / used_weight) * 100
        else:
            percentage = 0

        # ---------------------------------
        # Grade
        # ---------------------------------

        grade_data = (
            GradingService.calculate_grade(
                percentage
            )
        )

        grade = grade_data["grade"]
        grade_point = grade_data[
            "grade_point"
        ]

        credit_hours = float(
            course.get(
                "credit_hours",
                0
            )
        )

        result = {
            "student_id": student_id,
            "offering_id": offering_id,
            "course_id": offering[
                "course_id"
            ],
            "course_name": course.get(
                "course_name",
                ""
            ),
            "semester": offering.get(
                "semester",
                ""
            ),
            "academic_year": offering.get(
                "academic_year",
                ""
            ),
            "credit_hours": credit_hours,
            "total_obtained": total_obtained,
            "total_possible": total_possible,
            "percentage": round(
                percentage,
                2
            ),
            "grade": grade,
            "grade_point": grade_point,
            "assessments": assessment_results
        }

        return result

    # ---------------------------------------------
    # Calculate Semester GPA
    # ---------------------------------------------

    @staticmethod
    def calculate_semester_gpa(
        student_id: str,
        semester: str,
        academic_year: str
    ):

        enrollments = list(
            db.enrollments.find({
                "student_id": student_id,
                "semester": semester,
                "status": {"$ne": "pending_advisor"}
            })
        )

        if not enrollments:

            raise HTTPException(
                status_code=404,
                detail=(
                    "No enrollments found "
                    "for this semester"
                )
            )

        course_results = []

        total_quality_points = 0
        total_credit_hours = 0

        for enrollment in enrollments:

            offering_id = enrollment.get(
                "offering_id"
            )

            if not offering_id:
                continue

            offering = db.course_offerings.find_one({
                "offering_id": offering_id
            })

            if not offering:
                continue

            if str(
                offering.get(
                    "academic_year",
                    ""
                )
            ) != str(academic_year):

                continue

            try:

                result = (
                    GradingService
                    .calculate_course_result(
                        student_id,
                        offering_id
                    )
                )

            except HTTPException:

                # Course not ready yet
                continue

            credit_hours = float(
                result["credit_hours"]
            )

            grade_point = float(
                result["grade_point"]
            )

            quality_points = (
                credit_hours
                * grade_point
            )

            total_quality_points += (
                quality_points
            )

            total_credit_hours += (
                credit_hours
            )

            course_results.append(
                result
            )

        if total_credit_hours == 0:

            raise HTTPException(
                status_code=400,
                detail=(
                    "No completed courses "
                    "available for GPA calculation"
                )
            )

        semester_gpa = (
            total_quality_points
            / total_credit_hours
        )

        return {
            "student_id": student_id,
            "semester": semester,
            "academic_year": academic_year,
            "semester_gpa": round(
                semester_gpa,
                2
            ),
            "total_credit_hours": (
                total_credit_hours
            ),
            "total_quality_points": round(
                total_quality_points,
                2
            ),
            "courses": course_results
        }

    # ---------------------------------------------
    # Calculate CGPA
    # ---------------------------------------------

    @staticmethod
    def calculate_cgpa(student_id: str):
        enrollments = list(
            db.enrollments.find({
                "student_id": student_id,
                "status": {"$ne": "pending_advisor"}
            })
        )

        total_quality_points = 0.0
        total_credit_hours = 0.0
        completed_semesters = set()

        for enrollment in enrollments:
            offering_id = enrollment.get("offering_id")
            if not offering_id:
                continue

            offering = db.course_offerings.find_one({
                "offering_id": offering_id
            })
            if not offering:
                continue

            try:
                result = GradingService.calculate_course_result(
                    student_id,
                    offering_id
                )
            except HTTPException:
                # Course is not fully graded/submitted yet
                continue

            credit_hours = float(result["credit_hours"])
            grade_point = float(result["grade_point"])

            total_quality_points += credit_hours * grade_point
            total_credit_hours += credit_hours

            sem = offering.get("semester")
            year = offering.get("academic_year")
            if sem and year:
                completed_semesters.add((sem, year))

        cgpa = 0.0
        if total_credit_hours > 0:
            cgpa = total_quality_points / total_credit_hours

        return {
            "student_id": student_id,
            "cgpa": round(cgpa, 2),
            "total_credit_hours": total_credit_hours,
            "semesters_completed": len(completed_semesters)
        }

    # ---------------------------------------------
    # Get Academic History
    # ---------------------------------------------

    @staticmethod
    def get_academic_history(student_id: str):
        enrollments = list(
            db.enrollments.find({
                "student_id": student_id,
                "status": {"$ne": "pending_advisor"}
            })
        )

        semesters = set()
        for enrollment in enrollments:
            offering_id = enrollment.get("offering_id")
            if not offering_id:
                continue
            offering = db.course_offerings.find_one({
                "offering_id": offering_id
            })
            if not offering:
                continue
            sem = offering.get("semester")
            year = offering.get("academic_year")
            if sem and year:
                semesters.add((sem, year))

        SEM_ORDER = {"Spring": 1, "Summer": 2, "Fall": 3}

        # Sort chronologically by year, then semester order
        sorted_semesters = sorted(
            list(semesters),
            key=lambda x: (int(x[1]) if str(x[1]).isdigit() else 0, SEM_ORDER.get(x[0], 0))
        )

        history = []
        for sem, year in sorted_semesters:
            try:
                gpa_info = GradingService.calculate_semester_gpa(
                    student_id, sem, year
                )
                history.append({
                    "semester": sem,
                    "academic_year": year,
                    "credits": gpa_info["total_credit_hours"],
                    "gpa": gpa_info["semester_gpa"]
                })
            except HTTPException:
                # No completed courses in this semester, skip
                continue

        return history