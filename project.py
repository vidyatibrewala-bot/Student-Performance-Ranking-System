from dataclasses import dataclass


# Default credits assigned automatically by subject index (1st, 2nd, 3rd, ...)
DEFAULT_SUBJECT_CREDITS: dict[str, float] = {
    "SUB1": 4.0,
    "SUB2": 4.0,
    "SUB3": 3.0,
    "SUB4": 3.0,
    "SUB5": 2.0,
}


def marks_to_grade_point(marks: float) -> float:
    """Converts 0-100 marks into a 10-point grade point."""
    if marks >= 90:
        return 10.0
    if marks >= 80:
        return 9.0
    if marks >= 70:
        return 8.0
    if marks >= 60:
        return 7.0
    if marks >= 50:
        return 6.0
    if marks >= 40:
        return 5.0
    return 0.0


@dataclass
class StudentRecord:
    roll_no: str
    name: str
    marks: list[float]
    credits: list[float]
    attendance: float

    @property
    def sgpa(self) -> float:
        """Automatically calculates SGPA from subject credits and grade points."""
        total_credits = sum(self.credits)
        if total_credits <= 0 or len(self.marks) != len(self.credits):
            return 0.0
        weighted_gp = sum(marks_to_grade_point(m) * c for m, c in zip(self.marks, self.credits))
        return round(weighted_gp / total_credits, 2)


class DSAStudentRankingSystem:
    def __init__(self, capacity: int = 100) -> None:
        self.capacity = capacity
        self.records: list[StudentRecord] = []

    @staticmethod
    def assign_credits(num_subjects: int) -> list[float]:
        """Automatically assigns credits based on the number of subjects."""
        assigned: list[float] = []
        for i in range(1, num_subjects + 1):
            code = f"SUB{i}"
            assigned.append(DEFAULT_SUBJECT_CREDITS.get(code, 3.0))
        return assigned

    def insert_student(self, student: StudentRecord) -> bool:
        if len(self.records) >= self.capacity:
            print("[!] Array capacity is full! Cannot insert more student records.")
            return False
        if any(s.roll_no.upper() == student.roll_no.upper() for s in self.records):
            print(f"[!] Roll number '{student.roll_no}' already exists.")
            return False
        self.records.append(student)
        return True

    def delete_student(self, roll_no: str) -> bool:
        target = roll_no.strip().upper()
        for i, st in enumerate(self.records):
            if st.roll_no.upper() == target:
                # Shift subsequent elements left to simulate contiguous array deletion
                for j in range(i, len(self.records) - 1):
                    self.records[j] = self.records[j + 1]
                self.records.pop()
                return True
        return False

    @staticmethod
    def _comes_before_by_rank(a: StudentRecord, b: StudentRecord) -> bool:
        """Primary key: higher SGPA; tie-breakers: higher attendance, then roll_no ascending."""
        if a.sgpa != b.sgpa:
            return a.sgpa > b.sgpa
        if a.attendance != b.attendance:
            return a.attendance > b.attendance
        return a.roll_no.upper() < b.roll_no.upper()

    def merge_sort_by_rank(self, arr: list[StudentRecord]) -> list[StudentRecord]:
        """Sorts records by rank in O(n log n) time and O(n) auxiliary space."""
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = self.merge_sort_by_rank(arr[:mid])
        right = self.merge_sort_by_rank(arr[mid:])
        return self._merge(left, right)

    def _merge(self, left: list[StudentRecord], right: list[StudentRecord]) -> list[StudentRecord]:
        merged: list[StudentRecord] = []
        i = j = 0
        while i < len(left) and j < len(right):
            if self._comes_before_by_rank(left[i], right[j]):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged

    def linear_search_by_name(self, query: str) -> list[StudentRecord]:
        """Performs an O(n) linear scan across the student array."""
        q = query.strip().lower()
        return [st for st in self.records if q in st.name.lower()]

    @staticmethod
    def binary_search_by_roll(sorted_by_roll: list[StudentRecord], target_roll: str) -> int:
        """Performs an O(log n) binary search on an array sorted by roll_no."""
        low, high = 0, len(sorted_by_roll) - 1
        target = target_roll.strip().upper()
        while low <= high:
            mid = low + (high - low) // 2
            mid_roll = sorted_by_roll[mid].roll_no.strip().upper()
            if mid_roll == target:
                return mid
            if mid_roll < target:
                low = mid + 1
            else:
                high = mid - 1
        return -1

    def display_leaderboard(self) -> None:
        if not self.records:
            print("\n[!] No student records available yet.")
            return
        ranked = self.merge_sort_by_rank(self.records)
        print("\n=== Student Performance Leaderboard (Merge Sort: O(n log n)) ===")
        print(f"{'Rank':<5} {'Roll No':<14} {'Name':<20} {'SGPA':<6} {'Attendance':<10}")
        print("-" * 65)
        for idx, st in enumerate(ranked, start=1):
            print(f"{idx:<5} {st.roll_no:<14} {st.name:<20} {st.sgpa:<6.2f} {st.attendance:<9.1f}%")


def read_non_empty(prompt: str) -> str:
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("Input cannot be empty. Please try again.")


def read_float(prompt: str, min_val: float | None = None, max_val: float | None = None) -> float:
    while True:
        try:
            val = float(input(prompt).strip())
            if min_val is not None and val < min_val:
                print(f"Value must be at least {min_val}.")
                continue
            if max_val is not None and val > max_val:
                print(f"Value must be at most {max_val}.")
                continue
            return val
        except ValueError:
            print("Please enter a valid numeric value.")


def read_int(prompt: str, min_val: int = 1) -> int:
    while True:
        try:
            val = int(input(prompt).strip())
            if val < min_val:
                print(f"Please enter an integer greater than or equal to {min_val}.")
                continue
            return val
        except ValueError:
            print("Please enter a valid integer.")


def add_student_interactive(system: DSAStudentRankingSystem) -> None:
    print("\n--- Add New Student Record ---")
    roll_no = read_non_empty("Roll Number: ").upper()
    name = read_non_empty("Student Name: ")
    num_subjects = read_int("Number of subjects: ", min_val=1)

    auto_credits = system.assign_credits(num_subjects)

    marks: list[float] = []
    for i in range(1, num_subjects + 1):
        m = read_float(
            f"  Subject {i} Marks (0-100) [Auto Credit: {auto_credits[i - 1]}]: ",
            min_val=0.0,
            max_val=100.0,
        )
        marks.append(m)

    attendance = read_float("Attendance Percentage (0-100): ", min_val=0.0, max_val=100.0)

    record = StudentRecord(
        roll_no=roll_no,
        name=name,
        marks=marks,
        credits=auto_credits,
        attendance=attendance,
    )
    if system.insert_student(record):
        print(
            f"[OK] Added {name} ({roll_no}) | "
            f"Auto Credits: {auto_credits} | Calculated SGPA: {record.sgpa:.2f}"
        )


def run_cli() -> None:
    system = DSAStudentRankingSystem(capacity=100)

    while True:
        print("\n================ STUDENT RANKING SYSTEM (DSA) ================")
        print("1. Add Student Record (Array Insert)")
        print("2. Display Ranked Leaderboard (Merge Sort)")
        print("3. Search Student by Roll No (Binary Search)")
        print("4. Search Student by Name (Linear Search)")
        print("5. Delete Student by Roll No (Array Shift Delete)")
        print("6. Show All Raw Records")
        print("0. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_student_interactive(system)
        elif choice == "2":
            system.display_leaderboard()
        elif choice == "3":
            if not system.records:
                print("[!] No records available to search.")
                continue
            target_roll = read_non_empty("Enter Roll No to search: ").upper()
            sorted_records = sorted(system.records, key=lambda s: s.roll_no.upper())
            pos = system.binary_search_by_roll(sorted_records, target_roll)
            if pos != -1:
                st = sorted_records[pos]
                print(
                    f"[Found at sorted index {pos}] Name: {st.name} | "
                    f"Roll No: {st.roll_no} | SGPA: {st.sgpa:.2f} | Attendance: {st.attendance:.1f}%"
                )
            else:
                print(f"[!] Roll No '{target_roll}' not found.")
        elif choice == "4":
            query = read_non_empty("Enter full or partial student name: ")
            matches = system.linear_search_by_name(query)
            if matches:
                print(f"\n[Linear Search] Found {len(matches)} match(es):")
                for st in matches:
                    print(f"  - {st.roll_no} | {st.name} | SGPA: {st.sgpa:.2f} | Att: {st.attendance:.1f}%")
            else:
                print("[!] No matching student record found.")
        elif choice == "5":
            target_roll = read_non_empty("Enter Roll No to delete: ").upper()
            if system.delete_student(target_roll):
                print(f"[OK] Deleted record for Roll No '{target_roll}'.")
            else:
                print(f"[!] Roll No '{target_roll}' not found.")
        elif choice == "6":
            if not system.records:
                print("[!] Student array is currently empty.")
            else:
                print("\n--- Current Array Contents ---")
                for idx, st in enumerate(system.records):
                    print(
                        f"[{idx}] {st.roll_no} | {st.name} | Marks: {st.marks} | "
                        f"Credits: {st.credits} | SGPA: {st.sgpa:.2f}"
                    )
        elif choice == "0":
            print("Exiting program. Best of luck with your DSA project!")
            break
        else:
            print("[!] Invalid choice. Please enter a number between 0 and 6.")


if __name__ == "__main__":
    run_cli()