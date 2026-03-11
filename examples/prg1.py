# Program to collect and save student data

# File to store the data
filename = "student_data.txt"

# Collect data from the user
students = []
print("Enter details of 5 students:")
for i in range(5):
    print(f"Student {i + 1}:")
    name = input("  Name: ")
    email = input("  Email: ")
    students.append(f"{name},{email}")

# Save data to the file
with open(filename, "w") as file:
    for student in students:
        file.write(student + "\n")

print(f"Student data saved to {filename}.")
