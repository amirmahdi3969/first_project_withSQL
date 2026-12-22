"""Functions part: all features of the program."""
import math
import os
import random

import cv2
import matplotlib.pyplot as plt
from docx2pdf import convert
from pdf2docx import Converter

import database

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "student.txt")
REPORT_FILE = os.path.join(BASE_DIR, "report.txt")

HOME = os.path.expanduser("~")
PICTURES = os.path.join(HOME, "Pictures")
DESKTOP = os.path.join(HOME, "Desktop")
IMAGE_PATH = r"c:\Users\DELL\Pictures\Saved Pictures\Screenshot 2026-11-27 035632.png"


# ---------- helpers ----------
def read_number(prompt, kind=int, minimum=None, maximum=None):
    """Ask until the user enters a valid number."""
    while True:
        try:
            value = kind(input(prompt))
        except ValueError:
            print("Please enter a number.")
            continue
        if not math.isfinite(value):  # rejects "nan" and "inf"
            print("Please enter a number.")
        elif minimum is not None and value < minimum:
            print(f"The number must be at least {minimum}.")
        elif maximum is not None and value > maximum:
            print(f"The number must be at most {maximum}.")
        else:
            return value


def confirm(prompt):
    return input(f"{prompt} (yes/no): ").strip().lower() == "yes"


# ---------- students (student.txt) ----------
def load_students():
    """Return a list of (name, score) pairs."""
    students = []
    if not os.path.exists(STUDENTS_FILE):
        return students
    with open(STUDENTS_FILE, "r", encoding="utf-8") as file:
        for line in file:
            parts = line.strip().split(",")
            if len(parts) != 2:
                continue
            try:
                students.append((parts[0].strip(), float(parts[1])))
            except ValueError:
                print(f"Skipped bad line: {line.strip()}")
    return students


def is_student_line(line):
    parts = line.strip().split(",")
    if len(parts) != 2:
        return False
    try:
        float(parts[1])
    except ValueError:
        return False
    return True


def save_students(students):
    # Keep lines the program cannot read, so saving never erases them
    bad_lines = []
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, "r", encoding="utf-8") as file:
            bad_lines = [line.rstrip("\n") for line in file
                         if line.strip() and not is_student_line(line)]
    with open(STUDENTS_FILE, "w", encoding="utf-8") as file:
        for name, score in students:
            file.write(f"{name},{score}\n")
        for line in bad_lines:
            file.write(line + "\n")


def show_students():
    students = load_students()
    if not students:
        print("No students yet.")
        return
    print("\nStudent list")
    print("-" * 30)
    for number, (name, score) in enumerate(students, start=1):
        print(f"{number}. {name}: {score}")
    print("-" * 30)


def add_student():
    name = input("Student name: ").strip()
    if not name or "," in name:
        print("Invalid name.")
        return
    score = read_number("Student score (0-20): ", float, 0, 20)
    students = load_students()
    students.append((name, score))
    save_students(students)
    print(f"Added {name} with score {score}.")


def analyze_class():
    students = load_students()
    if not students:
        print("No scores yet.")
        return
    scores = [score for _, score in students]
    print("\nClass information")
    print(f"Number of students: {len(scores)}")
    print(f"Class average: {sum(scores) / len(scores):.2f}")
    print(f"Highest score: {max(scores)}")
    print(f"Failed (below 10): {sum(s < 10 for s in scores)}")
    print(f"Conditional (below 12): {sum(s < 12 for s in scores)}")
    print("\nStudent results")
    for name, score in students:
        status = "pass" if score >= 10 else "fail"
        print(f"{name}: {score} -> {status}")


def delete_student():
    show_students()
    students = load_students()
    if not students:
        return
    number = read_number("Number to delete (0 to cancel): ", int, 0, len(students))
    if number == 0 or not confirm("Are you sure?"):
        return
    name, score = students.pop(number - 1)
    save_students(students)
    print(f"Deleted {name} (score {score}).")


def save_report():
    students = load_students()
    lines = ["=" * 40, "Final score report", "=" * 40]
    if students:
        scores = [score for _, score in students]
        failed = [f"- {name}: {score}" for name, score in students if score < 10]
        lines.append(f"Number of students: {len(scores)}")
        lines.append(f"Average score: {sum(scores) / len(scores):.2f}")
        lines.append(f"Highest score: {max(scores)}")
        lines.append("\nFailed students:")
        lines.extend(failed or ["No one failed."])
    else:
        lines.append("No scores recorded.")
    lines += ["=" * 40, "End of report"]
    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    print(f"Report saved: {REPORT_FILE}")


# ---------- game: number duel against the computer ----------
LEVELS = {1: ("Easy", 50), 2: ("Medium", 100), 3: ("Hard", 500)}
duel_score = {"you": 0, "computer": 0}  # kept until the program closes


def heat(distance, size):
    if distance <= size * 0.05:
        return "BURNING!"
    if distance <= size * 0.15:
        return "Warm"
    return "Cold"


def computer_pick(level, low, high):
    if level == 1:
        return random.randint(low, high)
    # smarter: aim near the middle of what is left
    middle = (low + high) // 2
    spread = (high - low) // (6 if level == 2 else 20)
    return random.randint(middle - spread, middle + spread)


def guess_number():
    print("\n*** NUMBER DUEL ***")
    print("You and the computer hunt the SAME secret number, taking turns.")
    print("Careful: every guess also helps your opponent!")
    print("Once per game, type -1 to X-ray the number (odd or even).")
    for key, (title, size) in LEVELS.items():
        print(f"{key}. {title} (1-{size})")
    level = read_number("Level (0 to cancel): ", int, 0, 3)
    if level == 0:
        return

    size = LEVELS[level][1]
    secret = random.randint(1, size)
    low, high = 1, size
    xray_used = False
    player = "you"

    while True:
        print(f"\nThe number is between {low} and {high}")
        if player == "you":
            guess = read_number("Your guess (0 = quit): ", int, -1, high)
            if guess == 0:
                print(f"The number was {secret}.")
                return
            if guess == -1:
                if xray_used:
                    print("X-ray already used.")
                else:
                    xray_used = True
                    print("X-ray: the number is", "even." if secret % 2 == 0 else "odd.")
                continue
            if guess < low:
                print(f"Choose from {low} to {high}.")
                continue
        else:
            guess = computer_pick(level, low, high)
            print(f"Computer guesses: {guess}")

        if guess == secret:
            break
        if guess < secret:
            low = guess + 1
            direction = "Go HIGHER"
        else:
            high = guess - 1
            direction = "Go LOWER"
        print(f"{direction}  |  {heat(abs(secret - guess), size)}")
        player = "computer" if player == "you" else "you"

    duel_score[player] += 1
    print("\nYOU WIN!" if player == "you" else f"\nThe computer wins! It was {secret}.")
    print(f"Score -> You {duel_score['you']} : {duel_score['computer']} Computer")


# ---------- photo ----------
def show_image(image, title, cmap=None):
    plt.imshow(image, cmap=cmap)
    plt.title(title)
    plt.axis("off")
    plt.show()


def save_image(image, file_name):
    path = os.path.join(PICTURES, file_name)
    if cv2.imwrite(path, image):
        print(f"Saved: {path}")
    else:
        print("Save failed.")


def resize_photo(image):
    width = read_number("Width: ", int, 1)
    height = read_number("Height: ", int, 1)
    resized = cv2.resize(image, (width, height))
    save_image(resized, "resized.jpg")
    show_image(cv2.cvtColor(resized, cv2.COLOR_BGR2RGB), f"Size {width} x {height}")


def crop_photo(image):
    max_y, max_x = image.shape[:2]
    print(f"Photo size: {max_x} x {max_y}")
    x1 = read_number("x1: ", int, 0, max_x - 1)
    x2 = read_number("x2: ", int, x1 + 1, max_x)
    y1 = read_number("y1: ", int, 0, max_y - 1)
    y2 = read_number("y2: ", int, y1 + 1, max_y)
    cropped = image[y1:y2, x1:x2]
    save_image(cropped, "cropped.jpg")
    show_image(cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB), "Crop")


def show_edges(image):
    edges = cv2.Canny(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), 100, 200)
    plt.figure(figsize=(12, 6))
    plt.subplot(1, 2, 1)
    plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    plt.title("Original photo")
    plt.axis("off")
    plt.subplot(1, 2, 2)
    plt.imshow(edges, cmap="gray")
    plt.title("Edges")
    plt.axis("off")
    plt.show()


def take_selfie():
    camera = cv2.VideoCapture(0)
    ok, frame = camera.read()
    camera.release()
    if ok:
        show_image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), "From your camera")
    else:
        print("Camera not available.")


def edit_photo(choice, image):
    if choice == "1":
        show_image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), "amir")
    elif choice == "2":
        blurred = cv2.GaussianBlur(image, (17, 17), 0)
        show_image(cv2.cvtColor(blurred, cv2.COLOR_BGR2RGB), "Blur")
    elif choice == "3":
        show_image(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), "Gray", cmap="gray")
    elif choice == "4":
        resize_photo(image)
    elif choice == "5":
        crop_photo(image)
    elif choice == "6":
        show_edges(image)


def photo_menu():
    image = cv2.imread(IMAGE_PATH)
    while True:
        print("\n1. Show  2. Blur  3. Gray  4. Resize")
        print("5. Crop  6. Edges  7. Selfie  0. Back")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice == "7":
            take_selfie()
        elif choice not in ("1", "2", "3", "4", "5", "6"):
            print("Wrong number, try again.")
        elif image is None:
            print(f"Photo not found: {IMAGE_PATH}")
        else:
            edit_photo(choice, image)


# ---------- PDF / Word ----------
def convert_menu():
    print("1. Word to PDF")
    print("2. PDF to Word")
    choice = input("Choose 1 or 2 (0 to cancel): ").strip()
    if choice not in ("1", "2"):
        return
    source_ext, target_ext = (".docx", ".pdf") if choice == "1" else (".pdf", ".docx")
    print("Only files on your Desktop.")
    name = input(f"File name (without {source_ext}): ").strip()
    source = os.path.join(DESKTOP, name + source_ext)
    target = os.path.join(DESKTOP, name + target_ext)
    if not os.path.exists(source):
        print(f"File not found: {source}")
        return
    try:
        if choice == "1":
            convert(source, target)
        else:
            converter = Converter(source)
            try:
                converter.convert(target)
            finally:
                converter.close()
        print(f"Done: {target}")
    except Exception as error:
        print(f"Conversion failed: {error}")


# ---------- database menu ----------
def choose_db_student():
    """Show the table and return the chosen ID, or None."""
    rows = database.get_students()
    print("\n<<< STUDENT LIST >>>")
    for student_id, name, age, score in rows:
        print(f"ID: {student_id} | NAME: {name} | AGE: {age} | SCORE: {score}")
    chosen = read_number("Student ID (0 to cancel): ")
    if chosen == 0:
        return None
    if chosen not in [row[0] for row in rows]:
        print("ID not found.")
        return None
    return chosen


def show_db_students():
    try:
        search = input("Name or ID to search (Enter = show all): ").strip()
        rows = database.get_students(search)
        if not rows:
            print("No student found.")
            return
        print("\n<<< STUDENT LIST >>>")
        for student_id, name, age, score in rows:
            print(f"ID: {student_id} | NAME: {name} | AGE: {age} | SCORE: {score}")
        print(f"Total: {len(rows)}")
    except database.DatabaseError as error:
        print(f"Database error: {error}")


def add_db_student():
    name = input("Student name: ").strip()
    if not name:
        print("Invalid name.")
        return
    age = read_number("Age: ", int, 1)
    score = read_number("Score (0-20): ", float, 0, 20)
    try:
        database.add_student(name, age, score)
        print(f"Added {name} to the database.")
    except database.DatabaseError as error:
        print(f"Database error: {error}")


def edit_db_student():
    try:
        student_id = choose_db_student()
        if student_id is None:
            return
        name = input("New name: ").strip()
        if not name:
            print("Invalid name. Nothing changed.")
            return
        age = read_number("New age: ", int, 1)
        score = read_number("New score (0-20): ", float, 0, 20)
        database.update_student(student_id, name, age, score)
        print("Student updated.")
    except database.DatabaseError as error:
        print(f"Database error: {error}")


def delete_db_student():
    try:
        student_id = choose_db_student()
        if student_id is None or not confirm("Are you sure?"):
            return
        database.delete_student(student_id)
        print("Student deleted.")
    except database.DatabaseError as error:
        print(f"Database error: {error}")

