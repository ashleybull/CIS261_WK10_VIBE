"""Student record and grade management program."""

from dataclasses import dataclass, field
import math
from pathlib import Path
from typing import Iterable, Optional


@dataclass
class Student:
    name: str
    student_id: str = ""
    test1: float = 0.0
    test2: float = 0.0
    test3: float = 0.0
    average: float = field(init=False)
    grade: str = field(init=False)

    @property
    def test_scores(self) -> list[float]:
        return [self.test1, self.test2, self.test3]

    @property
    def id(self) -> str:
        return self.student_id

    def __post_init__(self) -> None:
        self.refresh_calculated_fields()

    def refresh_calculated_fields(self) -> None:
        self.average = calculate_average(self.test_scores)
        self.grade = calculate_letter_grade(self.average)


def calculate_average(test_scores: Iterable[float]) -> float:
    """Return the average score, or 0.0 when no scores are supplied."""
    scores = list(test_scores)
    if not scores:
        return 0.0
    if any(not math.isfinite(score) or score < 0 or score > 100 for score in scores):
        raise ValueError("Test scores must be between 0 and 100.")
    return sum(scores) / len(scores)


def calculate_letter_grade(test_scores: Iterable[float] | float) -> str:
    """Convert test scores or an average score to a letter grade."""
    average = (
        float(test_scores)
        if isinstance(test_scores, (int, float))
        else calculate_average(test_scores)
    )
    if not math.isfinite(average) or not 0 <= average <= 100:
        raise ValueError("Average score must be between 0 and 100.")
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def calculate_grade(test_scores: Iterable[float] | float) -> str:
    """Backward-friendly alias for calculate_letter_grade."""
    return calculate_letter_grade(test_scores)


class StudentRecords:
    def __init__(self, filename: str = "student_grades.txt") -> None:
        self.students: dict[str, Student] = {}
        self.filename = filename

    def add_student(
        self,
        name: str,
        student_id: str = "",
        test1: float = 0.0,
        test2: float = 0.0,
        test3: float = 0.0,
    ) -> Student:
        cleaned_name = name.strip()
        if not cleaned_name:
            raise ValueError("Student name cannot be empty.")
        cleaned_id = str(student_id).strip()
        if not cleaned_id:
            raise ValueError("Student ID cannot be empty.")

        scores = [float(test1), float(test2), float(test3)]
        if any(score < 0 or score > 100 for score in scores):
            raise ValueError("Test scores must be between 0 and 100.")
        if cleaned_id.lower() in self.students:
            raise ValueError(f"A student with ID '{cleaned_id}' already exists.")

        student = Student(cleaned_name, cleaned_id, scores[0], scores[1], scores[2])
        self.students[cleaned_id.lower()] = student
        return student

    def get_student(self, student_id: str) -> Optional[Student]:
        return self.students.get(str(student_id).strip().lower())

    def add_test_score(self, student_id: str, test_number: int, score: float) -> Student:
        student = self.get_student(student_id)
        if student is None:
            raise KeyError(f"Student ID '{student_id}' was not found.")
        if test_number not in (1, 2, 3):
            raise ValueError("Test number must be 1, 2, or 3.")
        if score < 0 or score > 100:
            raise ValueError("Test score must be between 0 and 100.")
        setattr(student, f"test{test_number}", float(score))
        student.refresh_calculated_fields()
        return student

    def add_score(self, student_id: str, score: float) -> Student:
        """Add or replace Test 1 for callers using a shorter API."""
        return self.add_test_score(student_id, 1, score)

    def remove_student(self, student_id: str) -> bool:
        return self.students.pop(str(student_id).strip().lower(), None) is not None

    def all_students(self) -> list[Student]:
        return sorted(self.students.values(), key=lambda student: student.name.lower())

    def search_by_name(self, name: str) -> list[Student]:
        search_name = name.strip().lower()
        return [
            student
            for student in self.all_students()
            if search_name in student.name.lower()
        ]

    def class_statistics(self) -> tuple[Optional[Student], Optional[Student], float]:
        students = self.all_students()
        if not students:
            return None, None, 0.0
        highest = max(students, key=lambda student: student.average)
        lowest = min(students, key=lambda student: student.average)
        class_average = sum(student.average for student in students) / len(students)
        return highest, lowest, class_average

    def save(self) -> bool:
        path = Path(self.filename)
        try:
            with path.open("w", encoding="utf-8") as file:
                for student in self.all_students():
                    file.write(
                        f"{student.name}|{student.student_id}|"
                        f"{student.test1:.2f}|{student.test2:.2f}|"
                        f"{student.test3:.2f}|{student.average:.2f}|"
                        f"{student.grade}\n"
                    )
            return True
        except OSError as error:
            print(f"Error saving student records: {error}")
            return False

    def load(self) -> int:
        path = Path(self.filename)
        if not path.exists():
            return 0

        loaded = 0
        try:
            with path.open("r", encoding="utf-8") as file:
                for line_number, line in enumerate(file, start=1):
                    fields = [field.strip() for field in line.strip().split("|")]
                    if len(fields) != 7:
                        print(f"Skipping invalid record on line {line_number}.")
                        continue
                    name, student_id, test1, test2, test3, _average, _grade = fields
                    try:
                        self.add_student(
                            name,
                            student_id,
                            float(test1),
                            float(test2),
                            float(test3),
                        )
                        loaded += 1
                    except (KeyError, ValueError) as error:
                        print(
                            f"Skipping invalid record on line {line_number}: {error}"
                        )
        except (OSError, UnicodeDecodeError) as error:
            print(f"Error loading student records: {error}")
        return loaded


def _read_number(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("Please enter a valid number.")


def display_all_students(records: StudentRecords) -> None:
    """Print every student in a formatted table."""
    students = records.all_students()
    print(
        f"{'Name':<20} {'ID':<12} {'Test 1':>7} "
        f"{'Test 2':>7} {'Test 3':>7} {'Average':>9} {'Grade':>5}"
    )
    print("-" * 72)
    if not students:
        print("(No student records)")
        return

    for student in students:
        print(
            f"{student.name:<20} {student.student_id:<12} "
            f"{student.test1:>7.2f} {student.test2:>7.2f} "
            f"{student.test3:>7.2f} {student.average:>9.2f} "
            f"{student.grade:>5}"
        )


def main() -> None:
    records = StudentRecords()
    records.load()
    print("Student Record Manager")

    while True:
        print("\n1. Add student")
        print("2. Add test score")
        print("3. View student")
        print("4. View all students")
        print("5. Search students by name")
        print("6. Class statistics")
        print("7. Save records")
        print("8. Reload records")
        print("9 or ESC. Quit")

        choice = input("Choose an option: ").strip()
        if choice == "\x1b":
            choice = "9"
        try:
            if choice == "1":
                name = input("Student name: ").strip()
                student_id = input("Student ID: ").strip()
                test1 = _read_number("Test 1 score (0-100): ")
                test2 = _read_number("Test 2 score (0-100): ")
                test3 = _read_number("Test 3 score (0-100): ")
                records.add_student(name, student_id, test1, test2, test3)
                print(f"Added {name} (ID: {student_id}).")
            elif choice == "2":
                student_id = input("Student ID: ").strip()
                test_number = int(input("Test number (1, 2, or 3): ").strip())
                score = _read_number("Test score (0-100): ")
                records.add_test_score(student_id, test_number, score)
                print("Test score updated.")
            elif choice == "3":
                student_id = input("Student ID: ").strip()
                student = records.get_student(student_id)
                if student is None:
                    print("Student not found.")
                else:
                    scores = ", ".join(f"{score:.2f}" for score in student.test_scores)
                    print(
                        f"{student.name} (ID: {student.student_id}): "
                        f"Scores: {scores}; Average: {student.average:.2f}; "
                        f"Grade: {student.grade}"
                    )
            elif choice == "4":
                display_all_students(records)
            elif choice == "5":
                name = input("Search name: ").strip()
                matches = records.search_by_name(name)
                if not matches:
                    print("No matching students.")
                for student in matches:
                    print(
                        f"{student.name} (ID: {student.student_id}) - "
                        f"Average: {student.average:.2f}, Grade: {student.grade}"
                    )
            elif choice == "6":
                highest, lowest, class_average = records.class_statistics()
                if highest is None:
                    print("No student records.")
                else:
                    print(
                        f"Highest average: {highest.name} ({highest.average:.2f})"
                    )
                    print(
                        f"Lowest average: {lowest.name} ({lowest.average:.2f})"
                    )
                    print(f"Class average: {class_average:.2f}")
            elif choice == "7":
                if records.save():
                    print(f"Records saved to {records.filename}.")
            elif choice == "8":
                records.students.clear()
                loaded = records.load()
                print(f"Loaded {loaded} student record(s).")
            elif choice == "9":
                print("Goodbye!")
                break
            else:
                print("Invalid option.")
        except (ValueError, KeyError) as error:
            print(error)


if __name__ == "__main__":
    main()