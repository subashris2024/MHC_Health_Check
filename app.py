# MHC - Master Health Checkup System (College Project)
# Back-end: Python Flask | Front-end: HTML + Bootstrap + JavaScript | Database: SQLite
# Run: python app.py  -> Chrome opens http://localhost:5000

import os, json, csv, io, sqlite3, hashlib, webbrowser, threading
from datetime import date, datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, session, flash, jsonify, Response

from fields import SECTIONS, LIMITS, SHOW_IF, LIST_TYPES, bmi_status, bp_status, cbg_status, section_rows

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or os.urandom(24)   # key is not written in the code (NFR-06)
DB = 'mhc.db'

# GM / CGM of each department (for escalation e-mails)
DEPTS = {
    'Operations':  {'gm': 'gm.operations@demo.com',  'cgm': 'cgm.plant@demo.com'},
    'Maintenance': {'gm': 'gm.maintenance@demo.com', 'cgm': 'cgm.plant@demo.com'},
    'Finance':     {'gm': 'gm.finance@demo.com',     'cgm': 'cgm.corporate@demo.com'},
    'HR':          {'gm': 'gm.hr@demo.com',          'cgm': 'cgm.corporate@demo`.com'},
}


# ------------------------------------------------------------------
# 1. Database
# ------------------------------------------------------------------
def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()


def create_tables():
    con = db()
    con.executescript('''
    CREATE TABLE IF NOT EXISTS users     (username TEXT PRIMARY KEY, password TEXT, name TEXT, dept TEXT, role TEXT);
    CREATE TABLE IF NOT EXISTS employees (prno TEXT PRIMARY KEY, name TEXT, dob TEXT, dept TEXT,
                                          intercom TEXT, shift TEXT, mobile TEXT, email TEXT);
    CREATE TABLE IF NOT EXISTS officers  (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE IF NOT EXISTS checkups  (id INTEGER PRIMARY KEY AUTOINCREMENT, prno TEXT, mhc_date TEXT,
                                          officer TEXT, data TEXT, entered_by TEXT, entered_name TEXT,
                                          entered_dept TEXT, created_at TEXT,
                                          UNIQUE(prno, mhc_date));
    CREATE TABLE IF NOT EXISTS status    (prno TEXT PRIMARY KEY, status TEXT, due_date TEXT, remarks TEXT);
    CREATE TABLE IF NOT EXISTS emails    (id INTEGER PRIMARY KEY AUTOINCREMENT, sent_at TEXT, type TEXT,
                                          to_addr TEXT, bcc TEXT, subject TEXT, body TEXT);
    ''')

    # sample data - only the first time
    if con.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0:
        con.executemany('INSERT INTO users VALUES (?,?,?,?,?)', [
            ('ohs', hash_pw('ohs123'), 'Saranya (OHS Staff)', 'Occupational Health Services', 'staff'),
            ('doctor', hash_pw('doctor123'), 'Dr. Meenakshi', 'Occupational Health Services', 'doctor'),
            ('hr', hash_pw('hr123'), 'Kavitha (HR - view only)', 'Human Resources', 'viewer'),
        ])
        con.executemany('INSERT INTO officers VALUES (?,?)', [(1, 'Dr. Meenakshi'), (2, 'Dr. Karthik'), (3, 'Dr. Fathima')])
        people = [
            ('1001', 'Arun Kumar', '1980-04-12', 'Operations', '4101', 'A', '+919876543210', '2026-01-15'),
            ('1002', 'Priya S', '1990-07-23', 'Finance', '4102', 'General', '9876500011', '2026-02-10'),
            ('1003', 'Senthil Nathan', '1975-11-02', 'Maintenance', '4103', 'B', '00919845012345', '2026-03-05'),
            ('1004', 'Divya R', '1988-01-30', 'HR', '4104', 'General', '919790011223', '2026-04-20'),
            ('1005', 'Karthik M', '1985-09-18', 'Operations', '4105', 'C', '9443322110', '2026-06-01'),
            ('1006', 'Lakshmi V', '1979-05-07', 'Finance', '4106', 'General', '9884455667', '2026-08-12'),
            ('1007', 'Ramesh G', '1970-12-25', 'Maintenance', '4107', 'A', '9600123456', '2026-09-25'),
            ('1008', 'Vignesh K', '1995-03-14', 'Operations', '4108', 'B', '9500987654', '2026-10-30'),
            ('1009', 'Anitha P', '1983-08-09', 'HR', '4109', 'General', '9840011122', '2026-11-15'),
            ('1010', 'Suresh B', '1978-06-21', 'Maintenance', '4110', 'C', '9790033344', '2026-12-28'),
        ]
        for p in people:
            con.execute('INSERT INTO employees VALUES (?,?,?,?,?,?,?,?)', (*p[:7], f'emp{p[0]}@demo.com'))
            con.execute('INSERT INTO status VALUES (?,?,?,?)', (p[0], 'Pending', p[7], ''))

        # one old checkup so "View History" has something to show
        old = {'prno': '1001', 'name': 'Arun Kumar', 'age': '44', 'dept': 'Operations', 'height': '172', 'weight': '74',
               'bmi': '25.0', 'bp': '128/84', 'cbg': '6.1', 'mhc_date': '2025-01-20', 'complaints': 'Nil',
               'diagnosis': 'Overweight', 'review': 'Diet and exercise advised', 'officer': 'Dr. Karthik'}
        con.execute('''INSERT INTO checkups (prno, mhc_date, officer, data, entered_by, entered_name, entered_dept, created_at)
                       VALUES (?,?,?,?,?,?,?,?)''', ('1001', '2025-01-20', 'Dr. Karthik', json.dumps(old), 'ohs',
                       'Saranya (OHS Staff)', 'Occupational Health Services', '2025-01-20 10:00'))
    con.commit()
    con.close()


# ------------------------------------------------------------------
# 2. Helpers
# ------------------------------------------------------------------
def login_required(*roles):
    """Page needs login. If roles are given, only those roles can open it (NFR-04, NFR-05)."""
    def wrapper(func):
        @wraps(func)
        def inner(*args, **kwargs):
            if 'user' not in session:
                return redirect('/')
            if roles and session['user']['role'] not in roles:
                flash('You are not allowed to open this page.', 'danger')
                return redirect('/dashboard')
            return func(*args, **kwargs)
        return inner
    return wrapper


def get_age(dob):
    return str((date.today() - date.fromisoformat(dob)).days // 365)


def clean_mobile(m):
    """Remove 91 / 00 prefix, never cut a valid 10 digit number (FR-12)."""
    d = ''.join(ch for ch in m if ch.isdigit())
    if len(d) > 10 and d.startswith('0091'):
        d = d[4:]
    elif len(d) > 10 and (d.startswith('91') or d.startswith('00')):
        d = d[2:]
    return d


# field name -> label, for clear error messages
LABELS = {f[1]: f[0] for sec in SECTIONS for f in sec['fields']}


def validate(data):
    """EP-09 and EP-10: required fields and number ranges."""
    errors = []
    if not data.get('name'):
        errors.append('Enter a valid PRNO')
    if not data.get('mhc_date'):
        errors.append('MHC Done Date is required')
    if not data.get('officer'):
        errors.append('Medical Officer is required')
    for field, (low, high) in LIMITS.items():
        value = data.get(field)
        if value:
            try:
                if not low <= float(value) <= high:
                    errors.append(f'{LABELS[field]} must be between {low} and {high}')
            except ValueError:
                errors.append(f'{LABELS[field]} must be a number')
    bp = data.get('bp', '')
    if bp and (len(bp) > 7 or not bp_status(bp)):
        errors.append('BP must be like 120/80')
    return errors


# make status functions usable inside the HTML templates
app.jinja_env.globals.update(section_rows=section_rows, SHOW_IF=SHOW_IF)


# ------------------------------------------------------------------
# 3. Login / Logout
# ------------------------------------------------------------------
@app.route('/', methods=['GET', 'POST'])
def login():
    con = db()
    if request.method == 'POST':
        if request.form.get('quick'):
            # Demo: one-click login button for each user (no password needed)
            user = con.execute('SELECT * FROM users WHERE username = ?', (request.form['quick'],)).fetchone()
        else:
            # Normal login with username + password
            user = con.execute('SELECT * FROM users WHERE username = ? AND password = ?',
                               (request.form['username'], hash_pw(request.form['password']))).fetchone()
        if user:
            con.close()
            session['user'] = {'username': user['username'], 'name': user['name'], 'dept': user['dept'], 'role': user['role']}
            return redirect('/dashboard')
        flash('Wrong username or password', 'danger')

    users = con.execute('SELECT username, name, dept, role FROM users').fetchall()
    con.close()
    return render_template('login.html', users=users)


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


# ------------------------------------------------------------------
# 4. Dashboard + status update (FR-19, FR-20)
# ------------------------------------------------------------------
@app.route('/dashboard')
@login_required()
def dashboard():
    con = db()
    rows = con.execute('''SELECT e.prno, e.name, e.dept, s.status, s.due_date, s.remarks,
                          (SELECT MAX(id) FROM checkups c WHERE c.prno = e.prno) AS last_id
                          FROM employees e JOIN status s ON s.prno = e.prno ORDER BY s.due_date''').fetchall()
    con.close()
    today = date.today().isoformat()
    employees = [dict(r, overdue=(r['status'] != 'Completed' and r['due_date'] < today)) for r in rows]
    return render_template('dashboard.html', employees=employees)


@app.route('/status/<prno>', methods=['POST'])
@login_required('staff')
def update_status(prno):
    con = db()
    con.execute('UPDATE status SET status = ?, remarks = ? WHERE prno = ?',
                (request.form['status'], request.form['remarks'], prno))
    con.commit()
    con.close()
    flash(f'Status updated for PRNO {prno}', 'success')
    return redirect('/dashboard')


# ------------------------------------------------------------------
# 5. MHC entry page (BRD: MHC Checkup Entry Page)
# ------------------------------------------------------------------
@app.route('/api/employees')
@login_required('staff', 'doctor')
def search_employees():
    """FR-04: auto-complete - employees whose PRNO or name matches what is typed."""
    q = '%' + request.args.get('q', '') + '%'
    con = db()
    rows = con.execute('SELECT prno, name, dept FROM employees WHERE prno LIKE ? OR name LIKE ? LIMIT 10', (q, q)).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/employee/<prno>')
@login_required('staff', 'doctor')
def get_employee(prno):
    """EP-01: called by JavaScript when PRNO is entered."""
    con = db()
    e = con.execute('SELECT * FROM employees WHERE prno = ?', (prno,)).fetchone()
    con.close()
    if not e:
        return jsonify({'error': 'Employee not found'}), 404
    return jsonify({'name': e['name'], 'age': get_age(e['dob']), 'dept': e['dept'], 'intercom': e['intercom'],
                    'shift': e['shift'], 'mobile': clean_mobile(e['mobile'])})


@app.route('/mhc', methods=['GET', 'POST'])
@login_required('staff', 'doctor')
def mhc():
    con = db()
    officers = [r['name'] for r in con.execute('SELECT name FROM officers')]

    if request.method == 'POST':
        # read all fields; checkbox groups become a list
        data = {}
        for key in request.form:
            values = request.form.getlist(key)
            data[key] = values if key in LIST_FIELDS else values[0]

        emp = con.execute('SELECT * FROM employees WHERE prno = ?', (data.get('prno'),)).fetchone()
        if emp:
            data.update(name=emp['name'], age=get_age(emp['dob']), dept=emp['dept'], intercom=emp['intercom'],
                        shift=emp['shift'], mobile=clean_mobile(emp['mobile']))
        else:
            data['name'] = ''
        errors = validate(data)
        # EP-13: no duplicate for same employee + same date
        if con.execute('SELECT id FROM checkups WHERE prno = ? AND mhc_date = ?',
                       (data.get('prno'), data.get('mhc_date'))).fetchone():
            errors.append('Checkup already saved for this employee on this date')

        if errors:
            for e in errors:
                flash(e, 'danger')
            con.close()
            return render_template('mhc.html', sections=SECTIONS, officers=officers, data=data)

        # EP-12: save + who entered it
        user = session['user']
        cur = con.execute('''INSERT INTO checkups (prno, mhc_date, officer, data, entered_by, entered_name, entered_dept, created_at)
                             VALUES (?,?,?,?,?,?,?,?)''',
                          (data['prno'], data['mhc_date'], data['officer'], json.dumps(data), user['username'],
                           user['name'], user['dept'], datetime.now().strftime('%Y-%m-%d %H:%M')))
        con.execute("UPDATE status SET status = 'Completed', remarks = ? WHERE prno = ?",
                    ('Checkup done on ' + data['mhc_date'], data['prno']))
        con.commit()
        con.close()
        flash('MHC record saved successfully', 'success')
        return redirect(f'/view/{cur.lastrowid}')

    con.close()
    data = {'prno': request.args.get('prno', ''), 'mhc_date': date.today().isoformat()}
    return render_template('mhc.html', sections=SECTIONS, officers=officers, data=data)


# names of all fields whose value is a list (so one ticked box is still saved as a list)
LIST_FIELDS = [f[1] for s in SECTIONS for f in s['fields'] if f[2] in LIST_TYPES]


# ------------------------------------------------------------------
# 6. View record + history + print (FR-07 to FR-18)
# ------------------------------------------------------------------
@app.route('/view/<int:id>')
@login_required('staff', 'doctor')
def view(id):
    con = db()
    rec = con.execute('SELECT * FROM checkups WHERE id = ?', (id,)).fetchone()
    if not rec:
        con.close()
        flash('Record not found', 'danger')
        return redirect('/dashboard')
    history = con.execute('SELECT * FROM checkups WHERE prno = ? AND id != ? ORDER BY mhc_date DESC',
                          (rec['prno'], id)).fetchall()
    con.close()
    return render_template('view.html', rec=rec, data=json.loads(rec['data']), sections=SECTIONS,
                           history=[json.loads(h['data']) for h in history])


# ------------------------------------------------------------------
# 7. Reports, CSV download, e-mails (FR-21 to FR-25)
# ------------------------------------------------------------------
@app.route('/reports')
@login_required()
def reports():
    con = db()
    today = date.today().isoformat()
    depts = con.execute('''SELECT e.dept, COUNT(*) AS total,
                           SUM(s.status = 'Completed') AS completed,
                           SUM(s.status != 'Completed' AND s.due_date < ?) AS overdue
                           FROM employees e JOIN status s ON s.prno = e.prno GROUP BY e.dept''', (today,)).fetchall()
    emails = con.execute('SELECT * FROM emails ORDER BY id DESC').fetchall()
    con.close()
    return render_template('reports.html', depts=depts, emails=emails, month=today[:7])


@app.route('/reports/csv')
@login_required('staff', 'doctor')
def report_csv():
    """FR-22: OHS Appraisal file (opens in Excel)."""
    con = db()
    rows = con.execute('''SELECT c.*, e.name, e.dept FROM checkups c JOIN employees e ON e.prno = c.prno
                          ORDER BY c.mhc_date DESC''').fetchall()
    con.close()
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(['PRNO', 'Name', 'Department', 'MHC Date', 'BMI', 'BP', 'CBG', 'Diagnosis', 'Medical Officer'])
    for r in rows:
        d = json.loads(r['data'])
        writer.writerow([r['prno'], r['name'], r['dept'], r['mhc_date'], d.get('bmi'), d.get('bp'),
                         d.get('cbg'), d.get('diagnosis'), r['officer']])
    return Response(out.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=OHS_Appraisal.csv'})


@app.route('/reports/send-emails', methods=['POST'])
@login_required('staff')
def send_emails():
    """Reminder up to 30 days late, GM after 30 days, CGM after 60 days (demo: saved, not really sent)."""
    month = request.form['month']                       # carry-forward: all pending cases due up to this month
    prefix = '[TEST] ' if request.form.get('test') else ''
    con = db()
    pending = con.execute('''SELECT e.*, s.due_date FROM employees e JOIN status s ON s.prno = e.prno
                             WHERE s.status != 'Completed' AND substr(s.due_date, 1, 7) <= ?''', (month,)).fetchall()
    for e in pending:
        days = (date.today() - date.fromisoformat(e['due_date'])).days
        if days > 60:
            mail_type, to = 'CGM Escalation', DEPTS[e['dept']]['cgm']
        elif days > 30:
            mail_type, to = 'GM Escalation', DEPTS[e['dept']]['gm']
        else:
            mail_type, to = 'Reminder', e['email']
        subject = f"{prefix}{mail_type}: MHC pending for {e['name']} (PRNO {e['prno']})"
        body = f"MHC of {e['name']} ({e['dept']}) was due on {e['due_date']}. Pending for {max(days, 0)} days."
        con.execute('INSERT INTO emails (sent_at, type, to_addr, bcc, subject, body) VALUES (?,?,?,?,?,?)',
                    (datetime.now().strftime('%Y-%m-%d %H:%M'), mail_type, to, 'ohs@demo.com', subject, body))
    con.commit()
    con.close()
    flash(f'{len(pending)} e-mail(s) sent (demo)', 'success')
    return redirect('/reports')


# ------------------------------------------------------------------
# 8. Start
# ------------------------------------------------------------------
if __name__ == '__main__':
    create_tables()
    url = 'http://localhost:5000'
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    if os.path.exists(chrome):
        webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(chrome))
    threading.Timer(1.5, lambda: webbrowser.get('chrome' if os.path.exists(chrome) else None).open(url)).start()
    print('MHC System running at', url)
    app.run(port=5000, debug=False)
