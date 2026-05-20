from flask import Flask, request, redirect, url_for, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "quiz_secret"

# =========================================================
# DATABASE
# =========================================================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="1312"
)

cursor = db.cursor(buffered=True)

cursor.execute("CREATE DATABASE IF NOT EXISTS quiz_app")
cursor.execute("USE quiz_app")

# =========================================================
# USERS TABLE
# =========================================================
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    password VARCHAR(50)
)
""")

# =========================================================
# QUESTIONS TABLE
# =========================================================
cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question TEXT,
    option1 TEXT,
    option2 TEXT,
    option3 TEXT,
    option4 TEXT,
    answer TEXT,
    type VARCHAR(20)
)
""")

# =========================================================
# REPORTS TABLE
# =========================================================
cursor.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    quiz_type VARCHAR(20),
    score INT,
    total INT,
    status VARCHAR(20),
    quiz_time DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# =========================================================
# MODERN UI
# =========================================================
TAILWIND_HEADER = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <script src="https://cdn.tailwindcss.com"></script>

    <title>Modern Quiz App</title>

    <style>

        body{
            background-image:
            linear-gradient(rgba(15,23,42,0.85), rgba(15,23,42,0.85)),
            url('https://images.unsplash.com/photo-1523240795612-9a054b0db644');

            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }

        .glass{
            background: rgba(255,255,255,0.10);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(255,255,255,0.2);
        }

        .hover-card{
            transition: 0.3s;
        }

        .hover-card:hover{
            transform: translateY(-5px) scale(1.02);
        }

    </style>

</head>

<body class="min-h-screen flex items-center justify-center p-6">

<div class="glass p-8 rounded-3xl shadow-2xl w-full max-w-6xl text-white">
"""

TAILWIND_FOOTER = """
</div>
</body>
</html>
"""

# =========================================================
# LOGIN
# =========================================================
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # ADMIN LOGIN
        if username == "root" and password == "tahoor@ayna":

            session["admin"] = True
            session["user"] = username

            return redirect(url_for("menu"))

        # USER LOGIN
        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )

        if cursor.fetchone():

            session["admin"] = False
            session["user"] = username

            return redirect(url_for("menu"))

        return TAILWIND_HEADER + """
        <div class="text-center">
            <h2 class="text-3xl font-bold text-red-400 mb-4">
                Invalid Username or Password
            </h2>

            <a href="/"
            class="bg-cyan-500 hover:bg-cyan-600 text-white px-5 py-3 rounded-xl">
                Try Again
            </a>
        </div>
        """ + TAILWIND_FOOTER

    return TAILWIND_HEADER + """

    <div class="max-w-md mx-auto text-center">

        <img
        src="https://cdn-icons-png.flaticon.com/512/3135/3135755.png"
        class="w-28 mx-auto mb-5">

        <h1 class="text-5xl font-black mb-2">
            Quiz Portal
        </h1>

        <p class="text-gray-200 mb-8">
            Smart Learning & Online Testing System
        </p>

        <form method="POST" class="space-y-4">

            <input
            type="text"
            name="username"
            placeholder="Username"
            class="w-full p-4 rounded-xl bg-white/20 text-white placeholder-gray-200 border border-white/30 outline-none"
            required>

            <input
            type="password"
            name="password"
            placeholder="Password"
            class="w-full p-4 rounded-xl bg-white/20 text-white placeholder-gray-200 border border-white/30 outline-none"
            required>

            <button
            type="submit"
            class="w-full bg-cyan-500 hover:bg-cyan-600 text-white py-4 rounded-xl font-bold text-lg">
                Login
            </button>

        </form>

        <div class="mt-6">

            <a href="/register"
            class="text-cyan-300 hover:text-white font-semibold">
                Create New Account
            </a>

        </div>

    </div>

    """ + TAILWIND_FOOTER

# =========================================================
# REGISTER
# =========================================================
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        cursor.execute(
            "INSERT INTO users(username,password) VALUES(%s,%s)",
            (username, password)
        )

        db.commit()

        return redirect(url_for("login"))

    return TAILWIND_HEADER + """

    <div class="max-w-md mx-auto text-center">

        <img
        src="https://cdn-icons-png.flaticon.com/512/1828/1828919.png"
        class="w-24 mx-auto mb-5">

        <h1 class="text-5xl font-black mb-8">
            Register
        </h1>

        <form method="POST" class="space-y-4">

            <input
            type="text"
            name="username"
            placeholder="Username"
            class="w-full p-4 rounded-xl bg-white/20 text-white placeholder-gray-200 border border-white/30 outline-none"
            required>

            <input
            type="password"
            name="password"
            placeholder="Password"
            class="w-full p-4 rounded-xl bg-white/20 text-white placeholder-gray-200 border border-white/30 outline-none"
            required>

            <button
            type="submit"
            class="w-full bg-green-500 hover:bg-green-600 text-white py-4 rounded-xl font-bold text-lg">
                Register
            </button>

        </form>

    </div>

    """ + TAILWIND_FOOTER

# =========================================================
# MENU
# =========================================================
@app.route("/menu")
def menu():

    admin = session.get("admin", False)

    html = TAILWIND_HEADER + f"""

    <div class="text-center mb-10">

        <img
        src="https://cdn-icons-png.flaticon.com/512/2995/2995620.png"
        class="w-28 mx-auto mb-4">

        <h1 class="text-5xl font-black">
            Main Menu
        </h1>

        <p class="text-gray-200 mt-3 text-lg">
            Welcome:
            <span class="font-bold text-cyan-300">
                {session.get("user")}
            </span>
        </p>

    </div>

    <div class="grid md:grid-cols-2 gap-6">

        <a href="/quiz/MCQ"
        class="hover-card bg-gradient-to-r from-cyan-500 to-blue-600 p-8 rounded-3xl text-center shadow-xl">

            <img
            src="https://cdn-icons-png.flaticon.com/512/2436/2436874.png"
            class="w-24 mx-auto mb-4">

            <h2 class="text-2xl font-black">
                Start MCQ Quiz
            </h2>

        </a>

        <a href="/quiz/TF"
        class="hover-card bg-gradient-to-r from-purple-500 to-pink-600 p-8 rounded-3xl text-center shadow-xl">

            <img
            src="https://cdn-icons-png.flaticon.com/512/3976/3976626.png"
            class="w-24 mx-auto mb-4">

            <h2 class="text-2xl font-black">
                True / False Quiz
            </h2>

        </a>

    </div>
    """

    # ADMIN CONTROLS
    if admin:

        html += """

        <div class="mt-12">

            <h2 class="text-3xl font-black mb-6">
                Admin Controls
            </h2>

            <div class="grid md:grid-cols-3 gap-5">

                <a href="/add/MCQ"
                class="hover-card bg-white/10 p-6 rounded-2xl text-center">

                    <img
                    src="https://cdn-icons-png.flaticon.com/512/1828/1828817.png"
                    class="w-16 mx-auto mb-3">

                    <h2 class="font-bold text-xl">
                        Add MCQ
                    </h2>

                </a>

                <a href="/add/TF"
                class="hover-card bg-white/10 p-6 rounded-2xl text-center">

                    <img
                    src="https://cdn-icons-png.flaticon.com/512/942/942748.png"
                    class="w-16 mx-auto mb-3">

                    <h2 class="font-bold text-xl">
                        Add T/F
                    </h2>

                </a>

                <a href="/report"
                class="hover-card bg-white/10 p-6 rounded-2xl text-center">

                    <img
                    src="https://cdn-icons-png.flaticon.com/512/2920/2920277.png"
                    class="w-16 mx-auto mb-3">

                    <h2 class="font-bold text-xl">
                        Reports
                    </h2>

                </a>

            </div>

        </div>
        """

    html += """

    <div class="mt-10 text-center">

        <a href="/logout"
        class="bg-red-500 hover:bg-red-600 px-8 py-4 rounded-2xl font-bold text-lg">
            Logout
        </a>

    </div>

    """ + TAILWIND_FOOTER

    return html

# =========================================================
# ADD QUESTION
# =========================================================
@app.route("/add/<qtype>", methods=["GET", "POST"])
def add_question(qtype):

    if not session.get("admin"):

        return TAILWIND_HEADER + """
        <h1 class="text-4xl font-bold text-red-400 text-center">
            Access Denied
        </h1>
        """ + TAILWIND_FOOTER

    if request.method == "POST":

        q = request.form["question"]
        o1 = request.form["o1"]
        o2 = request.form["o2"]
        o3 = request.form.get("o3", "")
        o4 = request.form.get("o4", "")
        ans = request.form["answer"]

        cursor.execute("""
        INSERT INTO questions
        (question, option1, option2, option3, option4, answer, type)
        VALUES(%s,%s,%s,%s,%s,%s,%s)
        """, (q, o1, o2, o3, o4, ans, qtype))

        db.commit()

        return redirect(url_for("menu"))

    return TAILWIND_HEADER + f"""

    <div class="max-w-3xl mx-auto">

        <h1 class="text-4xl font-black mb-8">
            Add {qtype} Question
        </h1>

        <form method="POST" class="space-y-4">

            <input
            name="question"
            placeholder="Question"
            class="w-full p-4 rounded-xl bg-white/20 border border-white/30 outline-none"
            required>

            <input
            name="o1"
            placeholder="Option 1"
            class="w-full p-4 rounded-xl bg-white/20 border border-white/30 outline-none"
            required>

            <input
            name="o2"
            placeholder="Option 2"
            class="w-full p-4 rounded-xl bg-white/20 border border-white/30 outline-none"
            required>

            {" " if qtype == "TF" else """

            <input
            name="o3"
            placeholder="Option 3"
            class="w-full p-4 rounded-xl bg-white/20 border border-white/30 outline-none">

            <input
            name="o4"
            placeholder="Option 4"
            class="w-full p-4 rounded-xl bg-white/20 border border-white/30 outline-none">

            """}

            <input
            name="answer"
            placeholder="Correct Answer"
            class="w-full p-4 rounded-xl bg-white/20 border border-white/30 outline-none"
            required>

            <button
            type="submit"
            class="w-full bg-cyan-500 hover:bg-cyan-600 py-4 rounded-xl font-bold text-lg">
                Save Question
            </button>

        </form>

    </div>

    """ + TAILWIND_FOOTER

# =========================================================
# QUIZ
# =========================================================
@app.route("/quiz/<qtype>", methods=["GET", "POST"])
def quiz(qtype):

    cursor.execute(
        "SELECT * FROM questions WHERE type=%s",
        (qtype,)
    )

    questions = cursor.fetchall()

    if not questions:

        return TAILWIND_HEADER + """
        <h1 class="text-4xl text-center font-bold text-red-400">
            No Questions Found
        </h1>
        """ + TAILWIND_FOOTER

    if "index" not in session:

        session["index"] = 0
        session["score"] = 0

    index = session["index"]

    # CHECK ANSWER
    if request.method == "POST":

        selected = request.form.get("answer")
        correct = questions[index][6]

        if selected == correct:
            session["score"] += 1

        session["index"] += 1

        index = session["index"]

    # QUIZ FINISH
    if index >= len(questions):

        score = session["score"]
        total = len(questions)

        status = "Pass" if score >= total / 2 else "Fail"

        cursor.execute("""
        INSERT INTO reports
        (username, quiz_type, score, total, status)
        VALUES(%s,%s,%s,%s,%s)
        """, (
            session.get("user"),
            qtype,
            score,
            total,
            status
        ))

        db.commit()

        session.pop("index", None)
        session.pop("score", None)

        return TAILWIND_HEADER + f"""

        <div class="text-center">

            <img
            src="https://cdn-icons-png.flaticon.com/512/2278/2278992.png"
            class="w-40 mx-auto mb-6">

            <h1 class="text-5xl font-black mb-4">
                Quiz Completed
            </h1>

            <div class="bg-white/10 rounded-3xl p-10">

                <h2 class="text-7xl font-black mb-4">
                    {score}/{total}
                </h2>

                <p class="text-3xl font-bold">
                    {status}
                </p>

            </div>

            <a href="/menu"
            class="inline-block mt-8 bg-cyan-500 hover:bg-cyan-600 px-8 py-4 rounded-2xl text-xl font-bold">

                Back To Menu

            </a>

        </div>

        """ + TAILWIND_FOOTER

    q = questions[index]

    options = (
        [q[2], q[3]]
        if qtype == "TF"
        else [q[2], q[3], q[4], q[5]]
    )

    option_html = ""

    for opt in options:

        if opt:

            option_html += f"""

            <label class="block bg-white/10 hover:bg-cyan-500/30 border border-white/20 p-5 rounded-2xl cursor-pointer transition duration-300">

                <input
                type="radio"
                name="answer"
                value="{opt}"
                required>

                <span class="ml-3 text-lg font-semibold">
                    {opt}
                </span>

            </label>

            """

    progress = int((index / len(questions)) * 100)

    return TAILWIND_HEADER + f"""

    <div class="mb-8">

        <div class="flex justify-between mb-2 text-sm font-bold text-gray-200">

            <span>
                Question {index + 1} / {len(questions)}
            </span>

            <span>
                {progress}% Complete
            </span>

        </div>

        <div class="w-full bg-gray-700 rounded-full h-3">

            <div
            class="bg-cyan-400 h-3 rounded-full"
            style="width:{progress}%">
            </div>

        </div>

    </div>

    <div class="bg-white/10 border border-white/20 p-8 rounded-3xl mb-8 shadow-lg">

        <div class="flex items-center gap-4 mb-4">

            <img
            src="https://cdn-icons-png.flaticon.com/512/3405/3405801.png"
            class="w-14">

            <h2 class="text-3xl font-black">
                {q[1]}
            </h2>

        </div>

    </div>

    <form method="POST" class="space-y-4">

        {option_html}

        <button
        type="submit"
        class="w-full mt-4 bg-cyan-500 hover:bg-cyan-600 py-4 rounded-2xl font-bold text-xl">

            {"Finish Quiz" if index == len(questions)-1 else "Next Question"}

        </button>

    </form>

    """ + TAILWIND_FOOTER

# =========================================================
# REPORT
# =========================================================
@app.route("/report")
def report():

    if not session.get("admin"):

        return TAILWIND_HEADER + """
        <h1 class="text-4xl font-bold text-red-400 text-center">
            Access Denied
        </h1>
        """ + TAILWIND_FOOTER

    cursor.execute("""
    SELECT username, quiz_type, score, total, status, quiz_time
    FROM reports
    ORDER BY quiz_time DESC
    """)

    reports = cursor.fetchall()

    rows = ""

    for r in reports:

        badge = """
        <span class="bg-green-500 px-3 py-1 rounded-full text-xs font-bold">
            PASS
        </span>
        """ if r[4] == "Pass" else """
        <span class="bg-red-500 px-3 py-1 rounded-full text-xs font-bold">
            FAIL
        </span>
        """

        rows += f"""
        <tr class="border-b border-white/10 hover:bg-white/10">

            <td class="p-4">{r[0]}</td>
            <td class="p-4">{r[1]}</td>
            <td class="p-4 font-bold text-cyan-300">
                {r[2]}/{r[3]}
            </td>
            <td class="p-4">{badge}</td>
            <td class="p-4 text-sm text-gray-300">
                {r[5]}
            </td>

        </tr>
        """

    return TAILWIND_HEADER + f"""

    <div class="flex justify-between items-center mb-8">

        <div>

            <h1 class="text-5xl font-black">
                Quiz Reports
            </h1>

            <p class="text-gray-300 mt-2">
                Admin Dashboard
            </p>

        </div>

        <a href="/menu"
        class="bg-cyan-500 hover:bg-cyan-600 px-6 py-3 rounded-xl font-bold">
            Back
        </a>

    </div>

    <div class="overflow-auto">

        <table class="w-full rounded-2xl overflow-hidden">

            <thead class="bg-cyan-500 text-black">

                <tr>

                    <th class="p-4 text-left">User</th>
                    <th class="p-4 text-left">Quiz Type</th>
                    <th class="p-4 text-left">Score</th>
                    <th class="p-4 text-left">Status</th>
                    <th class="p-4 text-left">Time</th>

                </tr>

            </thead>

            <tbody>

                {rows}

            </tbody>

        </table>

    </div>

    """ + TAILWIND_FOOTER

# =========================================================
# LOGOUT
# =========================================================
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))

# =========================================================
# RUN APP
# =========================================================
if __name__ == "__main__":
    app.run(debug=True)