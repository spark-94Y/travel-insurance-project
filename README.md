# 🌍 Travel Shield: Online Travel Insurance MVP

**Travel Shield** is a feature-rich travel insurance management system. Designed for a college assignment, it provides a full end-to-end experience for purchasing insurance, filing claims, and managing a travel insurance business through an administrative dashboard.

---

## 🛠️ Technology Stack
- **Backend**: Python 3.x, Flask
- **Database**: **MySQL 8.0+**
- **Security**: Werkzeug (Password Hashing)
- **Frontend**: Vanilla CSS3, HTML5, Google Fonts

---

## 🚀 How to Run (Setup for Your Friend/Professor)

To run this project on another computer, follow these exact steps:

### 1. Database Setup (Crucial!)
Since this project uses MySQL, you must first recreate the database:
1.  Open **MySQL Workbench** or your preferred SQL tool.
2.  Open and run the file **`database.sql`** located in the root of this project.
    *   This will create the `travel_insurance` database and all required tables.
    *   It also creates a default Admin account (`admin` / `admin123`).

### 2. Configure Credentials
Every laptop has its own MySQL password. To connect properly:
1.  Open **`app.py`**.
2.  Locate the **`DB_CONFIG`** section at the top of the file (around line 14).
3.  Change the `"password": "..."` value to match your own local MySQL password.

### 3. Install Requirements
Make sure you have the necessary Python libraries installed:
```bash
pip install flask pymysql werkzeug
```

### 4. Start the Application
Run the main script:
```bash
python app.py
```
Access the application at: `http://127.0.0.1:5000/`

---

## 🔑 Default Admin (Owner) Account
- **Username**: `admin`
- **Password**: `admin123`
*(Admins can view all policies and approve/reject claims in the dashboard.)*

---

## 📂 Project Structure
- `app.py`: Core application logic and MySQL connectivity.
- `database.sql`: The primary database initialization script.
- `static/`: Contains the global styles (`style.css`) and background visuals.
- `templates/`: All HTML interfaces (Admin Dashboard, Claims, Login, etc.).

---

*This project highlights the integration of a Python-Flask backend with a persistent MySQL relational database.*
