from flask import Blueprint, render_template, request, redirect, session, url_for, flash
from werkzeug.utils import secure_filename
import os
import sys
import time
# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
from extensions import db
from models import Complaint
from config import Config

student_bp = Blueprint("student", __name__)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@student_bp.route("/student")
def dashboard():
    if "user_id" not in session or session.get("role") != "student":
        return redirect("/")
    
    complaints = Complaint.query.filter_by(user_id=session["user_id"]).order_by(Complaint.created_at.desc()).all()
    return render_template("student_dashboard.html", complaints=complaints)

@student_bp.route("/raise", methods=["GET", "POST"])
def raise_complaint():
    if "user_id" not in session or session.get("role") != "student":
        return redirect("/")
    
    if request.method == "POST":
        category = request.form.get("category")
        description = request.form.get("description", "").strip()
        
        if not category or not description:
            flash("Category and description are required", "error")
            return redirect("/raise")
        
        image_path = None
        if "image" in request.files:
            image = request.files["image"]
            if image and image.filename and allowed_file(image.filename):
                filename = secure_filename(image.filename)
                timestamp = str(int(time.time() * 1000))
                filename = f"{timestamp}_{filename}"
                filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
                image.save(filepath)
                image_path = filename
        
        complaint = Complaint(
            user_id=session["user_id"],
            category=category,
            description=description,
            image_path=image_path,
            status="Pending"
        )
        db.session.add(complaint)
        db.session.commit()
        
        flash("Complaint raised successfully!", "success")
        return redirect("/student")
    
    return render_template("raise_complaint.html")
