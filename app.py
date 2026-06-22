from flask import Flask, request, redirect, render_template
import mysql.connector
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE")
    )


@app.route("/", methods=["GET", "POST"])
def home():

    conn = get_db_connection()
    cursor = conn.cursor()

    # Add User
    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]

        cursor.execute(
            "INSERT INTO users (name, email) VALUES (%s, %s)",
            (name, email)
        )

        conn.commit()

        return redirect("/")

    # Fetch Users
    cursor.execute("""
        SELECT id, name, email, created_at
        FROM users
        ORDER BY created_at ASC
    """)

    users = cursor.fetchall()

    # Dashboard Statistics
    total_users = len(users)

    if users:
        latest_user = users[0][1]
    else:
        latest_user = "N/A"

    db_status = "Connected ✅"

    conn.close()

    return render_template(
        "index.html",
        users=users,
        total_users=total_users,
        latest_user=latest_user,
        db_status=db_status
    )


@app.route("/delete/<int:id>")
def delete_user(id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM users WHERE id = %s",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000
    )