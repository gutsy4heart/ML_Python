import os
import random
from datetime import datetime

users_file = "users.txt"
scores_file = "scores.txt"

# ---------- USERS ----------

def load_users():
    users = {}
    if os.path.exists(users_file):
        with open(users_file) as f:
            for line in f:
                username, password = line.strip().split(",")
                users[username] = password
    return users


def register(users):
    print("=== Register ===")
    username = input("Username: ")
    while username in users:
        username = input("Username already exists. Try again: ")

    password = input("Password (min 8 chars): ")
    while len(password) < 8:
        password = input("Too short. Try again: ")

    users[username] = password
    with open(users_file, "a") as f:
        f.write(username + "," + password + "\n")

    return username


def login(users):
    print("=== Login ===")
    username = input("Username: ")
    password = input("Password: ")

    if username in users and users[username] == password:
        return username
    else:
        print("Login failed.")
        return None


# ---------- QUIZ ----------

questions = [
    ["What is RAM used for?", ["Permanent","Temporary","Cooling","Internet"], 1, 1],
    ["CPU stands for?", ["Central Processing Unit","Primary","Upload","Utility"], 0, 1],
    ["Binary 1010 = ?", ["8","9","10","12"], 2, 2],
    ["School network?", ["WAN","LAN","MAN","PAN"], 1, 1],
    ["Iteration means?", ["Choice","Repeat","Store","Convert"], 1, 1],
    ["Secondary storage?", ["CPU","RAM","SSD","Cache"], 2, 1],
    ["Algorithm is?", ["Language","Steps","Math","Hardware"], 1, 1],
    ["Encryption?", ["Compress","Secure","Delete","Speed"], 1, 1],
    ["Strong password?", ["123","qwerty","P@7x!kL9#2","111"], 2, 2],
    ["HTTPS provides?", ["Speed","Encryption","Large files","Unlimited"], 1, 1]
]


def run_quiz(name):
    random.shuffle(questions)
    score = 0

    for q in questions:
        print("\n" + q[0])
        print("A)", q[1][0])
        print("B)", q[1][1])
        print("C)", q[1][2])
        print("D)", q[1][3])

        answer = input("A/B/C/D: ").upper()
        index = "ABCD".index(answer)

        if index == q[2]:
            score += q[3]
        else:
            score -= 1
            if score < 0:
                score = 0

    print(name, "your final score is", score)

    with open(scores_file, "a") as f:
        f.write(str(datetime.now()) + "," + name + "," + str(score) + "\n")

    show_leaderboard()


def show_leaderboard():
    if not os.path.exists(scores_file):
        return

    scores = []
    with open(scores_file) as f:
        for line in f:
            time, name, score = line.strip().split(",")
            scores.append((int(score), name))

    scores.sort(reverse=True)

    print("\n=== TOP 5 ===")
    for i in range(min(5, len(scores))):
        print(i+1, scores[i][1], "-", scores[i][0])


# ---------- MAIN ----------

print("Welcome to GCSE Computer Science Quiz!")

users = load_users()

while True:
    choice = input("\n1) Login  2) Register  3) Exit: ")

    if choice == "1":
        user = login(users)
    elif choice == "2":
        user = register(users)
    elif choice == "3":
        break
    else:
        continue

    if user:
        name = input("Enter display name: ")
        if name == "":
            name = user

        again = "Y"
        while again == "Y":
            run_quiz(name)
            again = input("Play again? Y/N: ").upper()