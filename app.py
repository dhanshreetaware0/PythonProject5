import logging
from flask import Flask, render_template_string, request, redirect, session
from pymongo import MongoClient
import datetime
import os

# ---------------- Flask Setup ----------------
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "secret123")

# ---------------- Logging ----------------
logging.basicConfig(level=logging.DEBUG)

@app.errorhandler(Exception)
def handle_exception(e):
    logging.exception("Unhandled Exception: %s", e)
    return "Internal Server Error", 500

# ---------------- MongoDB Setup ----------------
MONGO_URI = os.environ.get("MONGO_URI") or "mongodb+srv://Admin75:Zvm%4006%263Yr@cluster0.fmumanf.mongodb.net/?appName=Cluster0"
client = MongoClient(MONGO_URI)
db = client["chat_db"]
messages_collection = db["messages"]

PASSWORD = "4321"

# ---------------- Routes ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["password"] == PASSWORD:
            session["user"] = request.form["username"]
            return redirect("/chat")

    return '''
    <h2>Login</h2>
    <form method="post">
        <input type="text" name="username" placeholder="Enter Name"><br><br>
        <input type="password" name="password" placeholder="Enter Password"><br><br>
        <button type="submit">Login</button>
    </form>
    '''

@app.route("/chat", methods=["GET", "POST"])
def chat():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        msg = request.form["message"]
        messages_collection.insert_one({
            "username": session["user"],
            "msg": msg,
            "time": datetime.datetime.now()
        })

    messages = list(messages_collection.find({}, {"_id": 0}))  # _id काढले

    html = '''
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <h1>Chat Room 💬</h1>

    <form method="post">
        <input type="text" name="message" placeholder="Type message">
        <button type="submit">Send</button>
    </form>

    <hr>

    {% for m in messages %}
        <p><b>{{m.username}}</b>: {{m.msg}}</p>
    {% endfor %}
    '''

    return render_template_string(html, messages=messages)

# ---------------- Run App ----------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, debug=True)