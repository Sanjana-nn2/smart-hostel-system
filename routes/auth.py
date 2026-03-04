from flask import Blueprint, render_template, request, redirect, session
import os
import sys
# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/", methods=["GET", "POST"])
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        role = request.form.get("role")
        
        if not username or not role:
            return redirect("/")
        
        # Get or create user
        user = User.query.filter_by(username=username, role=role).first()
        if not user:
            user = User(username=username, role=role)
            db.session.add(user)
            db.session.commit()
        
        session["user_id"] = user.id
        session["username"] = user.username
        session["role"] = user.role
        
        return redirect("/admin" if role == "admin" else "/student")
    
    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/")
