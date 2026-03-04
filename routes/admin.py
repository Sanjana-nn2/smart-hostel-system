from flask import Blueprint, render_template, request, redirect, session, jsonify
from sqlalchemy import func
import os
import sys
# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
from extensions import db
from models import Complaint

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/admin")
def admin_dashboard():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/")
    
    category_filter = request.args.get("category", "")
    query = Complaint.query
    
    if category_filter:
        query = query.filter_by(category=category_filter)
    
    complaints = query.order_by(Complaint.created_at.desc()).all()
    categories = ["Food", "Water", "Electricity", "Cleanliness"]
    
    return render_template("admin_dashboard.html", complaints=complaints, categories=categories, current_category=category_filter)

@admin_bp.route("/update/<int:id>", methods=["POST"])
def update_status(id):
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/")
    
    complaint = Complaint.query.get_or_404(id)
    new_status = request.form.get("status")
    
    if new_status in ["Pending", "In Progress", "Resolved"]:
        complaint.status = new_status
        db.session.commit()
    
    return redirect("/admin")

@admin_bp.route("/analytics")
def analytics():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/")
    
    data = db.session.query(
        Complaint.category, func.count(Complaint.id)
    ).group_by(Complaint.category).all()
    
    # Return JSON for chart
    if request.args.get("format") == "json":
        return jsonify({
            "categories": [item[0] for item in data],
            "counts": [item[1] for item in data]
        })
    
    return render_template("analytics.html", data=data)
