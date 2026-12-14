# python_basics_practice.py
# All the Python examples from the class chat, in one file.
# Run: python python_basics_practice.py


def section(title):
    print(f"\n--- {title} ---")


# 1. Arithmetic
section("1. Arithmetic")
print(10 + 20)
print(100 - 40)
print(10 * 5)
print(100 / 5)

# 2. Variables
section("2. Variables")
student_name = "Arun"
student_marks = 85
student_age = 21

print(student_name)
print(student_marks)
print(student_age)

# 3. Data types
section("3. Data types")
name = "Priya"
age = 21
marks = 89.5
passed = True

print(type(name))
print(type(age))
print(type(marks))
print(type(passed))

# 4. Lists
section("4. Lists")
marks = [85, 90, 75, 60, 95]

print(marks)

# 5. Total and average
section("5. Total and average")
marks = [85, 90, 75, 60, 95]

total = sum(marks)
average = total / len(marks)

print("Total Marks:", total)
print("Average Marks:", average)

# 6. Highest and lowest
section("6. Highest and lowest")
marks = [85, 90, 75, 60, 95]

print("Highest Marks:", max(marks))
print("Lowest Marks:", min(marks))

# 7. Pass or fail
section("7. Pass or fail")
marks = [85, 90, 45, 60, 35, 95]

for mark in marks:
    if mark >= 50:
        print(mark, "Pass")
    else:
        print(mark, "Fail")

# 8. Finding missing values
section("8. Finding missing values")
marks = [85, 90, None, 60, 95]

for mark in marks:
    if mark is None:
        print("Missing Value Found")
    else:
        print("Available:", mark)

# 9. Finding duplicates
section("9. Finding duplicates")
student_ids = [101, 102, 103, 101, 104, 102]

for student_id in student_ids:
    if student_ids.count(student_id) > 1:
        print("Duplicate:", student_id)

# 10. Removing duplicates with set() (order not guaranteed)
section("10. Removing duplicates with set()")
student_ids = [101, 102, 103, 101, 104, 102]

unique_ids = list(set(student_ids))

print(unique_ids)

# 11. Removing duplicates and keeping the original order
section("11. Removing duplicates, keeping order")
student_ids = [101, 102, 103, 101, 104, 102]

unique_ids = list(dict.fromkeys(student_ids))

print(unique_ids)
