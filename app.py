from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql
import pymysql.cursors
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = "super_secret_key_travel_mvp"

# ===========================
# DATABASE CONFIGURATION
# ===========================
# IMPORTANT: If sharing this project, edit these values to match your local MySQL setup.
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Cyxuvimr@45", # Change this to your MySQL password
    "database": "travel_insurance",
    "autocommit": True
}

def get_db():
    # Use a fresh connection per request
    db = pymysql.connect(**DB_CONFIG)
    return db

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "error")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --------------- AUTH ROUTES ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        db = get_db()
        cursor = db.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            flash("Username already exists", "error")
            db.close()
            return redirect(url_for("register"))
        
        hashed_pw = generate_password_hash(password)
        cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)", (username, hashed_pw, 'customer'))
        db.close()
        flash("Registration successful. Please login.", "success")
        return redirect(url_for("login"))
        
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        db = get_db()
        cursor = db.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        db.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for("admin_dashboard" if user['role'] == 'admin' else "apply"))
                
        flash("Invalid username or password", "error")
        return redirect(url_for("login"))
        
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# --------------- MAIN ROUTES ----------------

@app.route("/")
@login_required
def apply():
    return render_template("apply.html")

@app.route("/submit", methods=["POST"])
@login_required
def submit():
    name = request.form["name"]
    age = request.form["age"]
    destination = request.form["destination"]
    start_date_str = request.form["start_date"]
    end_date_str = request.form["end_date"]
    plan = request.form["plan"]
    
    # Add-ons handling
    addons = request.form.getlist("addons")
    addons_str = ", ".join(addons)

    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
    days = (end_date - start_date).days
    
    if days < 1: days = 1 

    daily_rate = 1.0 if plan == "Basic" else 2.0
    
    # Calculate costs for add-ons
    addon_cost = 0.0
    if "Adventure Sports" in addons:
        addon_cost += 20.0
    if "Electronics Cover" in addons:
        addon_cost += (2.0 * days)

    total_cost = (days * daily_rate) + addon_cost

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO policies (user_id, full_name, age, destination, start_date, end_date, plan, addons, cost) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (session['user_id'], name, age, destination, start_date_str, end_date_str, plan, addons_str, total_cost)
    )
    db.close()
    return redirect(url_for("policies"))

@app.route("/admin_dashboard")
@login_required
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for("policies"))
        
    db = get_db()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    # Get stats
    cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'customer'")
    users_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count, SUM(cost) as total_rev FROM policies")
    pol_stats = cursor.fetchone()
    policies_count = pol_stats['count']
    total_rev = pol_stats['total_rev'] or 0.0
    
    cursor.execute("SELECT COUNT(*) as count FROM claims WHERE status = 'Pending'")
    pending_claims = cursor.fetchone()['count']
    
    cursor.execute("SELECT p.*, u.username FROM policies p JOIN users u ON p.user_id = u.id ORDER BY p.id DESC")
    records = cursor.fetchall()
    
    cursor.execute("SELECT c.*, p.full_name, u.username FROM claims c JOIN policies p ON c.policy_id = p.id JOIN users u ON c.user_id = u.id ORDER BY c.id DESC")
    claims = cursor.fetchall()
    
    db.close()
    return render_template("admin_dashboard.html", 
        policies=records, 
        claims=claims, 
        stats={'users': users_count, 'policies': policies_count, 'revenue': total_rev, 'pending_claims': pending_claims}
    )

@app.route("/policies")
@login_required
def policies():
    if session.get('role') == 'admin':
        return redirect(url_for("admin_dashboard"))
        
    db = get_db()
    cursor = db.cursor(pymysql.cursors.DictCursor) 
    cursor.execute("SELECT * FROM policies WHERE user_id = %s", (session['user_id'],))
    records = cursor.fetchall()
    cursor.execute("SELECT * FROM claims WHERE user_id = %s", (session['user_id'],))
    claims = cursor.fetchall()
    db.close()
    return render_template("policies.html", policies=records, claims=claims)

@app.route("/update/<int:id>", methods=["GET", "POST"])
@login_required
def update_policy(id):
    db = get_db()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    cursor.execute("SELECT * FROM policies WHERE id = %s", (id,))
    policy = cursor.fetchone()
    if not policy or (policy['user_id'] != session['user_id'] and session.get('role') != 'admin'):
        flash("Unauthorized", "error")
        db.close()
        return redirect(url_for("policies"))
        
    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        destination = request.form["destination"]
        start_date_str = request.form["start_date"]
        end_date_str = request.form["end_date"]
        plan = request.form["plan"]
        addons = request.form.getlist("addons")
        addons_str = ", ".join(addons)
        
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
        days = (end_date - start_date).days
        if days < 1: days = 1
        daily_rate = 1.0 if plan == "Basic" else 2.0
        
        addon_cost = 0.0
        if "Adventure Sports" in addons:
            addon_cost += 20.0
        if "Electronics Cover" in addons:
            addon_cost += (2.0 * days)

        total_cost = (days * daily_rate) + addon_cost

        cursor.execute(
            """UPDATE policies 
               SET full_name=%s, age=%s, destination=%s, start_date=%s, end_date=%s, plan=%s, addons=%s, cost=%s 
               WHERE id=%s""",
            (name, age, destination, start_date_str, end_date_str, plan, addons_str, total_cost, id)
        )
        db.close()
        return redirect(url_for("policies"))
    
    db.close()
    return render_template("update.html", policy=policy)

@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete_policy(id):
    confirmation = request.form.get("confirmation", "").strip().lower()
    if confirmation == "confirm":
        db = get_db()
        cursor = db.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT user_id FROM policies WHERE id = %s", (id,))
        policy = cursor.fetchone()
        if policy and (policy['user_id'] == session['user_id'] or session.get('role') == 'admin'):
            cursor.execute("DELETE FROM policies WHERE id = %s", (id,))
        db.close()
    
    if session.get('role') == 'admin':
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("policies"))

# --------------- CLAIMS ROUTES ----------------

@app.route("/file_claim/<int:policy_id>", methods=["GET", "POST"])
@login_required
def file_claim(policy_id):
    db = get_db()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    
    cursor.execute("SELECT * FROM policies WHERE id = %s AND user_id = %s", (policy_id, session['user_id']))
    policy = cursor.fetchone()
    
    if not policy:
        flash("Policy not found or unauthorized.", "error")
        db.close()
        return redirect(url_for("policies"))
        
    if request.method == "POST":
        incident_type = request.form["incident_type"]
        description = request.form["description"]
        claim_amount = request.form["claim_amount"]
        
        cursor.execute(
            "INSERT INTO claims (policy_id, user_id, incident_type, description, claim_amount) VALUES (%s, %s, %s, %s, %s)",
            (policy_id, session['user_id'], incident_type, description, claim_amount)
        )
        db.close()
        flash("Claim submitted successfully.", "success")
        return redirect(url_for("policies"))
        
    db.close()
    return render_template("file_claim.html", policy=policy)

@app.route("/update_claim/<int:claim_id>", methods=["POST"])
@login_required
def update_claim(claim_id):
    if session.get('role') != 'admin':
        return redirect(url_for('policies'))
        
    action = request.form.get('action')
    status = 'Approved' if action == 'approve' else 'Rejected'
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE claims SET status = %s WHERE id = %s", (status, claim_id))
    db.close()
    
    flash(f"Claim {status}", "success")
    return redirect(url_for("admin_dashboard"))

if __name__ == "__main__":
    app.run(debug=True)
