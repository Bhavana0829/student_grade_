
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os

FILE = "students.json"
SUBJECTS = ["English", "Python", "Maths", "Science", "Computer"]

students = {}

def load_data():
    global students
    if os.path.exists(FILE):
        try:
            with open(FILE, "r") as f:
                students = json.load(f)
        except (json.JSONDecodeError, OSError):
            students = {}

def save_data():
    with open(FILE, "w") as f:
        json.dump(students, f, indent=4)

def calculate(marks):
    total = sum(marks)
    percentage = total / len(marks)

    if percentage >= 90:
        grade, gpa = "A+", 10
    elif percentage >= 80:
        grade, gpa = "A", 9
    elif percentage >= 70:
        grade, gpa = "B", 8
    elif percentage >= 60:
        grade, gpa = "C", 7
    elif percentage >= 50:
        grade, gpa = "D", 6
    elif percentage >= 40:
        grade, gpa = "E", 5
    else:
        grade, gpa = "F", 0

    return total, percentage, grade, gpa

def refresh_table():
    for item in tree.get_children():
        tree.delete(item)

    for sid, data in students.items():
        total, percentage, grade, gpa = calculate(data["marks"])
        tree.insert("", "end", values=(
            sid, data["name"], total,
            f"{percentage:.2f}%", grade, gpa
        ))

    update_dashboard()

def update_dashboard():
    count = len(students)
    avg = 0

    if count:
        avg = sum(
            calculate(s["marks"])[1]
            for s in students.values()
        ) / count

    count_label.config(text=str(count))
    average_label.config(text=f"{avg:.2f}%")

def clear_fields():
    id_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)

    for entry in mark_entries:
        entry.delete(0, tk.END)

def add_student():
    sid = id_entry.get().strip()
    name = name_entry.get().strip()

    if not sid or not name:
        messagebox.showerror("Error", "Enter Student ID and Name")
        return

    if sid in students:
        messagebox.showerror("Error", "Student ID already exists")
        return

    marks = []

    try:
        for entry in mark_entries:
            value = float(entry.get())
            if not 0 <= value <= 100:
                raise ValueError
            marks.append(value)
    except ValueError:
        messagebox.showerror(
            "Invalid Marks",
            "Enter valid marks between 0 and 100 for all subjects."
        )
        return

    students[sid] = {"name": name, "marks": marks}
    save_data()
    refresh_table()
    clear_fields()

    messagebox.showinfo("Success", "Student added successfully!")

def select_student(event=None):
    selected = tree.selection()

    if not selected:
        return

    values = tree.item(selected[0], "values")
    sid = str(values[0])

    id_entry.delete(0, tk.END)
    id_entry.insert(0, sid)

    name_entry.delete(0, tk.END)
    name_entry.insert(0, students[sid]["name"])

    for entry, mark in zip(mark_entries, students[sid]["marks"]):
        entry.delete(0, tk.END)
        entry.insert(0, str(mark))

def update_student():
    sid = id_entry.get().strip()

    if sid not in students:
        messagebox.showerror("Error", "Select an existing student")
        return

    name = name_entry.get().strip()

    if not name:
        messagebox.showerror("Error", "Enter student name")
        return

    try:
        marks = [float(e.get()) for e in mark_entries]
        if any(m < 0 or m > 100 for m in marks):
            raise ValueError
    except ValueError:
        messagebox.showerror(
            "Error", "All marks must be between 0 and 100"
        )
        return

    students[sid] = {"name": name, "marks": marks}
    save_data()
    refresh_table()
    clear_fields()

    messagebox.showinfo("Success", "Student updated successfully!")

def delete_student():
    sid = id_entry.get().strip()

    if sid not in students:
        messagebox.showerror("Error", "Select a student first")
        return

    if messagebox.askyesno(
        "Confirm Delete", "Delete this student record?"
    ):
        del students[sid]
        save_data()
        refresh_table()
        clear_fields()
        messagebox.showinfo("Success", "Student deleted!")

def generate_report():
    sid = id_entry.get().strip()

    if sid not in students:
        selected = tree.selection()
        if selected:
            sid = str(tree.item(selected[0], "values")[0])

    if sid not in students:
        messagebox.showerror("Error", "Select a student first")
        return

    data = students[sid]
    total, percentage, grade, gpa = calculate(data["marks"])

    report = f"""
========================================
          STUDENT REPORT CARD
========================================

Student ID   : {sid}
Student Name : {data['name']}

----------------------------------------
SUBJECT                 MARKS
----------------------------------------
"""

    for subject, mark in zip(SUBJECTS, data["marks"]):
        report += f"{subject:<22} {mark}/100\n"

    report += f"""
----------------------------------------
Total Marks  : {total}/500
Percentage   : {percentage:.2f}%
Letter Grade : {grade}
GPA          : {gpa}/10
Result       : {"PASS" if percentage >= 40 else "FAIL"}
========================================
"""

    print(report)

    path = filedialog.asksaveasfilename(
        defaultextension=".txt",
        initialfile=f"Report_{sid}.txt",
        filetypes=[("Text files", "*.txt")]
    )

    if path:
        with open(path, "w") as f:
            f.write(report)

        messagebox.showinfo("Success", "Report card saved successfully!")

def show_statistics():
    if not students:
        messagebox.showinfo("Statistics", "No student records available")
        return

    percentages = [
        calculate(s["marks"])[1]
        for s in students.values()
    ]

    passed = sum(p >= 40 for p in percentages)

    messagebox.showinfo(
        "Class Statistics",
        f"Total Students: {len(students)}\n"
        f"Class Average: {sum(percentages)/len(percentages):.2f}%\n"
        f"Highest Percentage: {max(percentages):.2f}%\n"
        f"Lowest Percentage: {min(percentages):.2f}%\n"
        f"Passed: {passed}\n"
        f"Failed: {len(students)-passed}"
    )

# Main window
load_data()

root = tk.Tk()
root.title("Student Grade Management System")
root.geometry("1100x720")
root.minsize(900, 600)
root.configure(bg="#eef2f7")

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    rowheight=30,
    font=("Arial", 10)
)
style.configure(
    "Treeview.Heading",
    font=("Arial", 10, "bold"),
    background="#243b64",
    foreground="white"
)

# Header
header = tk.Frame(root, bg="#243b64", height=75)
header.pack(fill="x")

tk.Label(
    header,
    text="STUDENT GRADE MANAGEMENT SYSTEM",
    bg="#243b64",
    fg="white",
    font=("Arial", 20, "bold")
).pack(pady=20)

# Dashboard
dashboard = tk.Frame(root, bg="#eef2f7")
dashboard.pack(fill="x", padx=20, pady=15)

card1 = tk.Frame(dashboard, bg="white", padx=35, pady=15)
card1.pack(side="left", padx=10)

tk.Label(card1, text="TOTAL STUDENTS",
         bg="white", fg="#555").pack()
count_label = tk.Label(
    card1, text="0", bg="white",
    fg="#243b64", font=("Arial", 22, "bold")
)
count_label.pack()

card2 = tk.Frame(dashboard, bg="white", padx=35, pady=15)
card2.pack(side="left", padx=10)

tk.Label(card2, text="CLASS AVERAGE",
         bg="white", fg="#555").pack()
average_label = tk.Label(
    card2, text="0%", bg="white",
    fg="#16845b", font=("Arial", 22, "bold")
)
average_label.pack()

# Input section
form = tk.LabelFrame(
    root, text=" Student Information ",
    bg="white", fg="#243b64",
    font=("Arial", 12, "bold"),
    padx=15, pady=15
)
form.pack(fill="x", padx=20, pady=10)

tk.Label(form, text="Student ID", bg="white").grid(
    row=0, column=0, padx=8, pady=8
)
id_entry = tk.Entry(form, width=20)
id_entry.grid(row=0, column=1, padx=8)

tk.Label(form, text="Student Name", bg="white").grid(
    row=0, column=2, padx=8
)
name_entry = tk.Entry(form, width=22)
name_entry.grid(row=0, column=3, padx=8)

mark_entries = []

for i, subject in enumerate(SUBJECTS):
    tk.Label(form, text=subject, bg="white").grid(
        row=1, column=i, pady=(15, 5)
    )

    entry = tk.Entry(form, width=13)
    entry.grid(row=2, column=i, padx=5)
    mark_entries.append(entry)

# Buttons
buttons = tk.Frame(root, bg="#eef2f7")
buttons.pack(pady=12)

def make_button(text, command, color):
    return tk.Button(
        buttons,
        text=text,
        command=command,
        bg=color,
        fg="white",
        font=("Arial", 10, "bold"),
        width=15,
        pady=9,
        relief="flat",
        cursor="hand2"
    )

make_button("Add Student", add_student, "#16845b").grid(
    row=0, column=0, padx=5
)
make_button("Update", update_student, "#2878c8").grid(
    row=0, column=1, padx=5
)
make_button("Delete", delete_student, "#d74747").grid(
    row=0, column=2, padx=5
)
make_button("Clear", clear_fields, "#64748b").grid(
    row=0, column=3, padx=5
)
make_button("Report Card", generate_report, "#7952b3").grid(
    row=0, column=4, padx=5
)
make_button("Statistics", show_statistics, "#168b91").grid(
    row=0, column=5, padx=5
)

# Student table
table_frame = tk.LabelFrame(
    root,
    text=" Student Records (Select a row to edit) ",
    bg="white",
    fg="#243b64",
    font=("Arial", 12, "bold"),
    padx=10,
    pady=10
)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

columns = (
    "ID", "Name", "Total Marks",
    "Percentage", "Grade", "GPA"
)

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=145)

tree.pack(fill="both", expand=True)
tree.bind("<<TreeviewSelect>>", select_student)

refresh_table()

root.mainloop()
