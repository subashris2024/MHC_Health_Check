# MHC - Master Health Checkup System (College Project)

A simple web app built from the two BRDs (MHC System and MHC Checkup Entry Page).

## Technology
| Part | Used |
|---|---|
| Front-end | HTML, Bootstrap 5.3, JavaScript (Jinja templates) |
| Back-end | Python (Flask) |
| Database | SQLite (built into Python) |

## How to run
1. Install Python 3.
2. Double-click `start.bat`. It installs Flask the first time, starts the server and opens Chrome at http://localhost:5000.

Or run it by hand: `pip install -r requirements.txt` and then `python app.py`.

To reset the data, stop the server and delete `mhc.db`. It is created again on the next start.

## Logins
| User | Password | Role |
|---|---|---|
| ohs | ohs123 | OHS Staff (everything) |
| doctor | doctor123 | Medical Officer (entry and view) |
| hr | hr123 | View only (cannot see health records) |

## Files
| File | Purpose |
|---|---|
| `app.py` | Flask app: database tables, sample data, login, all pages |
| `fields.py` | The 16 form sections, value limits, BMI / BP / CBG status logic |
| `templates/base.html` | Common layout and menu |
| `templates/login.html` | Login |
| `templates/dashboard.html` | Counts, employee status, update status |
| `templates/mhc.html` | MHC entry form: Step 1 → Next → Step 2 → Submit |
| `templates/view.html` | View record, View History, print (2 A4 pages) |
| `templates/reports.html` | Department report, CSV download, reminder / escalation e-mails |
| `static/mhc.js` | PRNO lookup, BMI / ratio calculation, BP mask, Next / Go Back |
| `static/style.css` | Colours and print layout |

## Page flow (from the BRD)
1. Enter the PRNO and the employee details appear.
2. Fill Step 1 (Employee Details to General Examination) and click **Next**.
3. Fill Step 2 (Nodes to Review and Diagnosis), select the Medical Officer and click **Submit**.
4. "MHC record saved successfully" is shown and the record opens. Print it from there.

## Database tables
`users`, `employees`, `officers`, `checkups` (form data saved as JSON), `status`, `emails`

Note: e-mails are saved in the `emails` table (demo), not really sent.
