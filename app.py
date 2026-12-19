
import os
import logging
from datetime import datetime, timezone
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, abort
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from prometheus_flask_exporter import PrometheusMetrics


# --------------------------------------------------
# DATABASE INITIALISATION
# --------------------------------------------------

db = SQLAlchemy()


# --------------------------------------------------
# DATABASE MODELS
# Define these OUTSIDE create_app()
# --------------------------------------------------

class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Task(db.Model):
    __tablename__ = "task"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="")
    priority = db.Column(db.String(20), default="Medium", nullable=False)
    status = db.Column(db.String(20), default="To do", nullable=False)
    due_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )
    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )


# --------------------------------------------------
# APPLICATION FACTORY
# --------------------------------------------------

def create_app(test_config=None):

    app = Flask(__name__)

    app.config.update(
        SECRET_KEY=os.getenv(
            "SECRET_KEY",
            "change-this-development-secret"
        ),
        SQLALCHEMY_DATABASE_URI=os.getenv(
            "DATABASE_URL",
            "sqlite:///devops_tasks.db"
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    logging.basicConfig(level=logging.INFO)

    db.init_app(app)

    PrometheusMetrics(app)

    # --------------------------------------------------
    # LOGIN PROTECTION
    # --------------------------------------------------

    def login_required(view):

        @wraps(view)
        def wrapped(*args, **kwargs):

            if "user_id" not in session:
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("login"))

            return view(*args, **kwargs)

        return wrapped

    # --------------------------------------------------
    # HOME PAGE
    # --------------------------------------------------

    @app.route("/")
    def index():

        if "user_id" in session:
            return redirect(url_for("dashboard"))

        return render_template("index.html")

    # --------------------------------------------------
    # USER REGISTRATION
    # --------------------------------------------------

    @app.route("/register", methods=["GET", "POST"])
    def register():

        if request.method == "POST":

            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            if len(username) < 3 or len(password) < 8:

                flash(
                    "Username must be at least 3 characters "
                    "and password at least 8.",
                    "danger"
                )

                return render_template("register.html")

            existing_user = User.query.filter_by(
                username=username
            ).first()

            if existing_user:

                flash(
                    "That username is already registered.",
                    "danger"
                )

                return render_template("register.html")

            user = User(username=username)
            user.set_password(password)

            db.session.add(user)
            db.session.commit()

            session["user_id"] = user.id
            session["username"] = user.username

            flash("Account created successfully.", "success")

            return redirect(url_for("dashboard"))

        return render_template("register.html")

    # --------------------------------------------------
    # USER LOGIN
    # --------------------------------------------------

    @app.route("/login", methods=["GET", "POST"])
    def login():

        if request.method == "POST":

            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            user = User.query.filter_by(
                username=username
            ).first()

            if user and user.check_password(password):

                session.clear()

                session["user_id"] = user.id
                session["username"] = user.username

                return redirect(url_for("dashboard"))

            flash("Invalid username or password.", "danger")

        return render_template("login.html")

    # --------------------------------------------------
    # LOGOUT
    # --------------------------------------------------

    @app.route("/logout")
    def logout():

        session.clear()

        flash("You have been signed out.", "info")

        return redirect(url_for("index"))

    # --------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------

    @app.route("/dashboard")
    @login_required
    def dashboard():

        tasks = Task.query.filter_by(
            owner_id=session["user_id"]
        ).order_by(
            Task.created_at.desc()
        ).all()

        counts = {
            "total": len(tasks),
            "todo": sum(t.status == "To do" for t in tasks),
            "doing": sum(t.status == "In progress" for t in tasks),
            "done": sum(t.status == "Done" for t in tasks),
        }

        query = request.args.get("q", "").strip().lower()

        if query:

            tasks = [
                t for t in tasks
                if query in t.title.lower()
                or query in (t.description or "").lower()
            ]

        status = request.args.get("status", "")

        if status in {"To do", "In progress", "Done"}:

            tasks = [
                t for t in tasks
                if t.status == status
            ]

        return render_template(
            "dashboard.html",
            tasks=tasks,
            counts=counts
        )

    # --------------------------------------------------
    # CREATE TASK
    # --------------------------------------------------

    @app.route("/tasks/new", methods=["GET", "POST"])
    @login_required
    def new_task():

        if request.method == "POST":

            title = request.form.get("title", "").strip()

            if not title:

                flash("Task title is required.", "danger")

                return render_template(
                    "task_form.html",
                    task=None
                )

            priority = request.form.get("priority", "Medium")
            status = request.form.get("status", "To do")

            if priority not in {"Low", "Medium", "High"}:
                abort(400)

            if status not in {"To do", "In progress", "Done"}:
                abort(400)

            due = request.form.get("due_date") or None

            task = Task(
                title=title,
                description=request.form.get(
                    "description", ""
                ).strip(),
                priority=priority,
                status=status,
                due_date=(
                    datetime.strptime(due, "%Y-%m-%d").date()
                    if due else None
                ),
                owner_id=session["user_id"]
            )

            db.session.add(task)
            db.session.commit()

            flash("Task created.", "success")

            return redirect(url_for("dashboard"))

        return render_template(
            "task_form.html",
            task=None
        )

    # --------------------------------------------------
    # EDIT TASK
    # --------------------------------------------------

    @app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_task(task_id):

        task = Task.query.filter_by(
            id=task_id,
            owner_id=session["user_id"]
        ).first_or_404()

        if request.method == "POST":

            title = request.form.get("title", "").strip()

            if not title:

                flash("Task title is required.", "danger")

                return render_template(
                    "task_form.html",
                    task=task
                )

            priority = request.form.get("priority", "Medium")
            status = request.form.get("status", "To do")

            if priority not in {"Low", "Medium", "High"}:
                abort(400)

            if status not in {"To do", "In progress", "Done"}:
                abort(400)

            task.title = title

            task.description = request.form.get(
                "description", ""
            ).strip()

            task.priority = priority
            task.status = status

            due = request.form.get("due_date") or None

            task.due_date = (
                datetime.strptime(due, "%Y-%m-%d").date()
                if due else None
            )

            db.session.commit()

            flash("Task updated.", "success")

            return redirect(url_for("dashboard"))

        return render_template(
            "task_form.html",
            task=task
        )

    # --------------------------------------------------
    # DELETE TASK
    # --------------------------------------------------

    @app.route("/tasks/<int:task_id>/delete", methods=["POST"])
    @login_required
    def delete_task(task_id):

        task = Task.query.filter_by(
            id=task_id,
            owner_id=session["user_id"]
        ).first_or_404()

        db.session.delete(task)
        db.session.commit()

        flash("Task deleted.", "info")

        return redirect(url_for("dashboard"))

    # --------------------------------------------------
    # HEALTH CHECK
    # --------------------------------------------------

    @app.route("/health")
    def health():

        return {
            "status": "ok",
            "service": "agile-task-manager"
        }, 200

    # --------------------------------------------------
    # DATABASE TABLE CREATION
    # --------------------------------------------------

    with app.app_context():
        db.create_all()

    return app


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

app = create_app()

app.User = User
app.Task = Task


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG") == "1"
    )
