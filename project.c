#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_STUDENTS 100
#define SUBJECTS 3

typedef struct {
    int rollNo;
    char name[50];
    float marks[SUBJECTS];
    float attendance;
    float sgpa;
} Student;

// Subject credits (total credits = 12)
const int CREDITS[SUBJECTS] = {4, 4, 4};

// Convert 0-100 marks to 10-point grade points
float getGradePoint(float mark) {
    float gp = (mark / 10.0f) + 1.0f;
    if (mark <= 0.0f) return 0.0f;
    if (gp > 10.0f) return 10.0f;
    return gp;
}

float calculateSGPA(const float marks[]) {
    float weightedSum = 0.0f;
    int totalCredits = 0;
    for (int i = 0; i < SUBJECTS; i++) {
        weightedSum += getGradePoint(marks[i]) * CREDITS[i];
        totalCredits += CREDITS[i];
    }
    return (totalCredits > 0) ? (weightedSum / totalCredits) : 0.0f;
}

int isDuplicateRoll(Student arr[], int count, int rollNo) {
    for (int i = 0; i < count; i++) {
        if (arr[i].rollNo == rollNo) {
            return 1;
        }
    }
    return 0;
}

void addStudent(Student arr[], int *count) {
    if (*count >= MAX_STUDENTS) {
        printf("\nError: Maximum limit (%d students) reached!\n", MAX_STUDENTS);
        return;
    }

    Student s;
    printf("\n--- Add Student ---\n");
    printf("Enter Roll Number: ");
    if (scanf("%d", &s.rollNo) != 1) {
        while (getchar() != '\n');
        printf("Invalid input!\n");
        return;
    }

    if (isDuplicateRoll(arr, *count, s.rollNo)) {
        printf("Error: Roll number %d already exists!\n", s.rollNo);
        return;
    }

    printf("Enter Name: ");
    scanf(" %49[^\n]", s.name);

    for (int i = 0; i < SUBJECTS; i++) {
        do {
            printf("Enter Marks for Subject %d (0-100, Credit %d): ", i + 1, CREDITS[i]);
            scanf("%f", &s.marks[i]);
            if (s.marks[i] < 0.0f || s.marks[i] > 100.0f) {
                printf("Marks must be between 0 and 100. Try again.\n");
            }
        } while (s.marks[i] < 0.0f || s.marks[i] > 100.0f);
    }

    do {
        printf("Enter Attendance (0-100): ");
        scanf("%f", &s.attendance);
        if (s.attendance < 0.0f || s.attendance > 100.0f) {
            printf("Attendance must be between 0 and 100. Try again.\n");
        }
    } while (s.attendance < 0.0f || s.attendance > 100.0f);

    s.sgpa = calculateSGPA(s.marks);
    arr[*count] = s;
    (*count)++;

    printf("Student added successfully! Calculated SGPA: %.2f\n", s.sgpa);
}

// Merge Sort (Descending by SGPA, tie-breaker by higher attendance, then lower rollNo)
int comesBefore(Student a, Student b) {
    if (a.sgpa != b.sgpa) return a.sgpa > b.sgpa;
    if (a.attendance != b.attendance) return a.attendance > b.attendance;
    return a.rollNo < b.rollNo;
}

void merge(Student arr[], int left, int mid, int right) {
    int n1 = mid - left + 1;
    int n2 = right - mid;

    Student *L = (Student *)malloc(n1 * sizeof(Student));
    Student *R = (Student *)malloc(n2 * sizeof(Student));

    for (int i = 0; i < n1; i++) L[i] = arr[left + i];
    for (int j = 0; j < n2; j++) R[j] = arr[mid + 1 + j];

    int i = 0, j = 0, k = left;
    while (i < n1 && j < n2) {
        if (comesBefore(L[i], R[j])) {
            arr[k++] = L[i++];
        } else {
            arr[k++] = R[j++];
        }
    }

    while (i < n1) arr[k++] = L[i++];
    while (j < n2) arr[k++] = R[j++];

    free(L);
    free(R);
}

void mergeSort(Student arr[], int left, int right) {
    if (left < right) {
        int mid = left + (right - left) / 2;
        mergeSort(arr, left, mid);
        mergeSort(arr, mid + 1, right);
        merge(arr, left, mid, right);
    }
}

void viewLeaderboard(Student arr[], int count) {
    if (count == 0) {
        printf("\nNo student records found.\n");
        return;
    }

    Student sorted[MAX_STUDENTS];
    for (int i = 0; i < count; i++) sorted[i] = arr[i];

    mergeSort(sorted, 0, count - 1);

    printf("\n==================== RANKED LEADERBOARD ====================\n");
    printf("%-6s %-10s %-22s %-8s %-12s\n", "Rank", "Roll No", "Name", "SGPA", "Attendance");
    printf("------------------------------------------------------------\n");
    for (int i = 0; i < count; i++) {
        printf("%-6d %-10d %-22s %-8.2f %-11.1f%%\n",
               i + 1, sorted[i].rollNo, sorted[i].name, sorted[i].sgpa, sorted[i].attendance);
    }
    printf("============================================================\n");
}

void searchStudent(Student arr[], int count) {
    if (count == 0) {
        printf("\nNo student records to search.\n");
        return;
    }

    int roll;
    printf("\nEnter Roll Number to search: ");
    scanf("%d", &roll);

    for (int i = 0; i < count; i++) {
        if (arr[i].rollNo == roll) {
            printf("\nStudent Found:\n");
            printf("Roll No    : %d\n", arr[i].rollNo);
            printf("Name       : %s\n", arr[i].name);
            printf("SGPA       : %.2f\n", arr[i].sgpa);
            printf("Attendance : %.1f%%\n", arr[i].attendance);
            return;
        }
    }
    printf("Student with Roll Number %d not found.\n", roll);
}

void deleteStudent(Student arr[], int *count) {
    if (*count == 0) {
        printf("\nNo student records to delete.\n");
        return;
    }

    int roll;
    printf("\nEnter Roll Number to delete: ");
    scanf("%d", &roll);

    for (int i = 0; i < *count; i++) {
        if (arr[i].rollNo == roll) {
            for (int j = i; j < *count - 1; j++) {
                arr[j] = arr[j + 1];
            }
            (*count)--;
            printf("Record for Roll Number %d deleted successfully.\n", roll);
            return;
        }
    }
    printf("Student with Roll Number %d not found.\n", roll);
}

int main() {
    Student students[MAX_STUDENTS];
    int count = 0;
    int choice;

    do {
        printf("\n--- Student Performance Ranking System ---\n");
        printf("1. Add Student\n");
        printf("2. View Ranked Leaderboard (Merge Sort)\n");
        printf("3. Search Student by Roll No\n");
        printf("4. Delete Student by Roll No\n");
        printf("5. Exit\n");
        printf("Enter your choice: ");

        if (scanf("%d", &choice) != 1) {
            while (getchar() != '\n');
            printf("Please enter a valid number.\n");
            continue;
        }

        switch (choice) {
            case 1: addStudent(students, &count); break;
            case 2: viewLeaderboard(students, count); break;
            case 3: searchStudent(students, count); break;
            case 4: deleteStudent(students, &count); break;
            case 5: printf("Exiting program...\n"); break;
            default: printf("Invalid choice! Try again.\n");
        }
    } while (choice != 5);

    return 0;
}
