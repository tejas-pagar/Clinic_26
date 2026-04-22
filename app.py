from flask import Flask, render_template, request, redirect, session
from db import get_db

app = Flask(__name__)
app.secret_key = "secret123"


# 🔐 LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    print("Login route hit")

    # If already logged in → go to dashboard
    if 'user' in session:
        return redirect('/')

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        print("Trying login:", username)

        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()

        if user:
            print("Login success")
            session['user'] = user[1]
            return redirect('/')
        else:
            print("Login failed")
            return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')


# 🔓 LOGOUT
@app.route('/logout')
def logout():
    print("Logout")
    session.pop('user', None)
    return redirect('/login')


# 🏠 DASHBOARD
@app.route('/')
def dashboard():
    print("Dashboard route hit")

    if 'user' not in session:
        print("User not logged in → redirecting to login")
        return redirect('/login')

    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT COUNT(*) FROM patients")
    patients = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM doctors")
    doctors = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM appointments")
    appointments = cursor.fetchone()[0]

    return render_template('dashboard.html',
                           patients=patients,
                           doctors=doctors,
                           appointments=appointments)


# 📋 VIEW PATIENTS
@app.route('/patients')
def patients():
    if 'user' not in session:
        return redirect('/login')

    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM patients")
    data = cursor.fetchall()

    return render_template('patients.html', patients=data)


# ➕ ADD PATIENT
@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO patients(name, age, gender, phone) VALUES (%s,%s,%s,%s)",
            (
                request.form['name'],
                request.form['age'],
                request.form['gender'],
                request.form['phone']
            )
        )
        db.commit()

        print("Patient added")
        return redirect('/patients')

    return render_template('add_patient.html')


# ➕ ADD DOCTOR
@app.route('/add_doctor', methods=['GET', 'POST'])
def add_doctor():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO doctors(name, specialization) VALUES (%s,%s)",
            (request.form['name'], request.form['spec'])
        )
        db.commit()

        print("Doctor added")
        return redirect('/')

    return render_template('add_doctor.html')


# 📅 APPOINTMENT
@app.route('/appointment', methods=['GET', 'POST'])
def appointment():
    if 'user' not in session:
        return redirect('/login')

    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM patients")
    patients = cursor.fetchall()

    cursor.execute("SELECT * FROM doctors")
    doctors = cursor.fetchall()

    if request.method == 'POST':
        cursor.execute(
            "INSERT INTO appointments(patient_id, doctor_id, date, time) VALUES (%s,%s,%s,%s)",
            (
                request.form['patient'],
                request.form['doctor'],
                request.form['date'],
                request.form['time']
            )
        )
        db.commit()

        print("Appointment booked")
        return redirect('/')

    return render_template('appointment.html',
                           patients=patients,
                           doctors=doctors)


# 🚀 RUN APP
if __name__ == "__main__":
    app.run(debug=True)