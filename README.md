# Student Record Management System (SRMS)

A Streamlit web application that performs Create, Read, Update, Delete (CRUD),
search, dashboard analytics, and CSV export using SQLite3.

## Folder structure

```text
project_2510992713/
├── app.py
├── requirements.txt
├── README.md
└── student_records.db   # created automatically on first run
```

## Run in VS Code

1. Open the `project_2510992713` folder in VS Code.
2. Open Terminal → New Terminal.
3. (Recommended) Create and activate a virtual environment:

   Windows:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Start the application from inside the `project_2510992713` folder:
   ```bash
   streamlit run app.py
   ```

6. Streamlit will print a local URL in the terminal, usually:
   `http://localhost:8501`

   Open that URL in your browser. The exact port may differ if 8501 is busy.

## Features

- Dashboard metrics: total students, departments, courses, average CGPA.
- Add student with required-field and email validation.
- View and filter student records.
- Update existing records using roll number.
- Delete records with a confirmation checkbox.
- Search by roll number, name, email, course, or department.
- Export displayed records to CSV.
- SQLite database is created automatically and persists between runs.
- Parameterized SQL statements are used for user-supplied values.

## Database

SQLite database: `student_records.db`

Table: `students`

Columns:
`student_id`, `roll_no`, `name`, `email`, `phone`, `gender`, `course`,
`department`, `semester`, `cgpa`, `address`, `admission_date`.

`student_id` is the auto-increment primary key. `roll_no` and `email` are unique.

## Notes

- Keep `student_records.db` in the same folder as `app.py`.
- Do not delete the database file if you want to retain your records.
- This is a local academic/demo application. For production use, add authentication,
  role-based access, backups, audit logs, and deployment security.
