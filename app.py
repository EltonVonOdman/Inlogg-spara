from flask import Flask, render_template, request, session, redirect, url_for
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = 'IcaElton44985'


DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'inlogg+spara'
}

def get_db_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        print(f"Fel vid anslutning till MySQL: {e}")
        return None

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()

    if not username or not password:
        return "Ange både användarnamn och lösenord.", 400

    conn = get_db_connection()
    if conn is None:
        return "Databasanslutning misslyckades", 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, username, password, full_name FROM users WHERE username = %s LIMIT 1",
            (username,)
        )
        user = cursor.fetchone()

        if user and user['password'] == password:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user.get('full_name') or user['username']
            return redirect(url_for('dashboard'))
        else:
            return "Ogiltigt användarnamn eller lösenord", 401

    except Error as e:
        print(f"Databasfel: {e}")
        return "Databasfel inträffade", 500
    finally:
        try:
            if conn.is_connected():
                cursor.close()
                conn.close()
        except:
            pass

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')

    # --- gjort av chat gpt: Hanterar POST och sparar ny användare i MySQL ---
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    full_name = request.form.get('full_name', '').strip() or None

    if not username or not password:
        return "Ange både användarnamn och lösenord.", 400

    conn = get_db_connection()
    if conn is None:
        return "Databasanslutning misslyckades", 500

    try:
        cursor = conn.cursor()
        # --- gjort av chat gpt: SQL-insert som sparar ny användare ---
        cursor.execute(
            "INSERT INTO users (username, password, full_name) VALUES (%s, %s, %s)",
            (username, password, full_name)
        )
        conn.commit()

        # --- gjort av chat gpt: Loggar in användaren direkt efter registrering ---
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, username, full_name FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['full_name'] = user.get('full_name') or user['username']
        return redirect(url_for('dashboard'))

    except Error as e:
        # --- gjort av chat gpt: Hantering av dubblett-användarnamn (MySQL error 1062) ---
        if hasattr(e, 'errno') and e.errno == 1062:
            return "Användarnamnet är upptaget. Välj ett annat.", 400
        print(f"Databasfel vid registrering: {e}")
        return "Kunde inte spara användaren.", 500
    finally:
        try:
            if conn.is_connected():
                cursor.close()
                conn.close()
        except:
            pass

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html', full_name=session.get('full_name'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
