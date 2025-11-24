import os
import json
import hashlib
import datetime
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import Workbook
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# FILE SETUP 

DATA_DIR = Path("fitness_tracker_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

USERS_FILE = DATA_DIR / "users.json"
DATA_FILE = DATA_DIR / "fitness_data.json"

KM_TO_MILES = 0.621371


# HELPERS 

def hash_pw(s):
    return hashlib.sha256(s.encode()).hexdigest()


def load_json(path, default):
    if path.exists():
        return json.loads(path.read_text())
    return default


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2))


users = load_json(USERS_FILE, {})
data = load_json(DATA_FILE, {})


# USER SYSTEM 

def create_user(username, password):
    if username in users:
        print("❌ Username exists.")
        return False

    users[username] = {"password_hash": hash_pw(password)}
    data[username] = []

    save_json(USERS_FILE, users)
    save_json(DATA_FILE, data)

    print("✅ Account created!")
    return True


def authenticate(username, password):
    return username in users and users[username]["password_hash"] == hash_pw(password)


# ACTIVITY ENTRY 

def add_entry(username, steps, calories, workout, distance_km):
    now = datetime.datetime.now()

    entry = {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "steps": int(steps),
        "calories": float(calories),
        "workout": workout,
        "distance_km": float(distance_km),
        "distance_miles": round(float(distance_km) * KM_TO_MILES, 2)
    }

    data[username].append(entry)
    save_json(DATA_FILE, data)

    print("\n✅ Activity Saved!")
    print(f"Date: {entry['date']}   Time: {entry['time']}")
    print(f"You walked {entry['distance_miles']} miles and burned {entry['calories']} calories.\n")


# VIEW HISTORY + GRAPH 

def show_history(username):
    entries = data.get(username, [])

    if not entries:
        print("\nNo data available.\n")
        return

    df = pd.DataFrame(entries)
    print("\n=========== YOUR HISTORY ===========\n")
    print(df)

    dates = pd.to_datetime(df["date"])
    miles = df["distance_miles"]
    calories = df["calories"]

    plt.figure(figsize=(10, 5))
    plt.plot(dates, miles, marker='o', label="Miles Walked")
    plt.plot(dates, calories, marker='s', label="Calories Burned")
    plt.xlabel("Date")
    plt.ylabel("Values")
    plt.title("Fitness Progress")
    plt.legend()
    plt.grid()
    plt.tight_layout()
    plt.show()


# EXPORT FEATURES 

def export_excel(username):
    entries = data.get(username, [])
    if not entries:
        print("❌ No data to export.")
        return

    df = pd.DataFrame(entries)
    file_path = DATA_DIR / f"{username}_fitness.xlsx"
    df.to_excel(file_path, index=False)

    print(f"✅ Excel Exported: {file_path}\n")


def export_pdf(username):
    entries = data.get(username, [])
    if not entries:
        print("❌ No data to export.")
        return

    file_path = DATA_DIR / f"{username}_fitness.pdf"
    c = canvas.Canvas(str(file_path), pagesize=letter)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(30, 750, "Fitness Tracker Report")

    c.setFont("Helvetica", 12)
    y = 720

    for entry in entries:
        text = (f"{entry['date']} {entry['time']} - "
                f"Steps: {entry['steps']}, Calories: {entry['calories']}, "
                f"Distance: {entry['distance_km']} km / {entry['distance_miles']} miles, "
                f"Workout: {entry['workout']}")
        c.drawString(30, y, text)
        y -= 18

        if y < 40:
            c.showPage()
            c.setFont("Helvetica", 12)
            y = 750

    c.save()
    print(f"✅ PDF Exported: {file_path}\n")


# 
# MAIN PROGRAM 

def main():
    print("\n============================")
    print("     FITNESS TRACKER APP    ")
    print("============================\n")

    while True:
        print("1. Login")
        print("2. Sign Up")
        print("3. Exit")

        ch = input("\nChoose: ")

        if ch == "1":
            username = input("\nUsername: ")
            password = input("Password: ")

            if not authenticate(username, password):
                print("❌ Invalid login.\n")
                continue

            print("\n✅ Login Successful!\n")

            while True:
                print("\n------ MENU ------")
                print("1. Add Entry")
                print("2. View History + Graph")
                print("3. Export Excel")
                print("4. Export PDF")
                print("5. Logout")

                op = input("\nChoose: ")

                if op == "1":
                    try:
                        steps = int(input("Steps: "))
                        calories = float(input("Calories: "))
                        workout = input("Workout Description: ")
                        distance = float(input("Distance (km): "))

                        add_entry(username, steps, calories, workout, distance)
                    except:
                        print("❌ Invalid input.")

                elif op == "2":
                    show_history(username)

                elif op == "3":
                    export_excel(username)

                elif op == "4":
                    export_pdf(username)

                elif op == "5":
                    print("Logged out.\n")
                    break

                else:
                    print("❌ Invalid option.")

        elif ch == "2":
            username = input("\nChoose username: ")
            password = input("Choose password: ")
            create_user(username, password)

        elif ch == "3":
            print("\nGoodbye!")
            break

        else:
            print("❌ Invalid Choice.\n")


if __name__ == "__main__":
    main()
