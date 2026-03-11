# Program to display student data

# File to read the data from
filename = "student_data.txt"

try:
    with open(filename, "r") as file:
        print("Student Details:")
        for line in file:
            email, name = line.strip().split(",")
            print(f"Name: {name}, Email: {email}")
except FileNotFoundError:
    print(f"Error: The file '{filename}' does not exist.")
