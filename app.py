import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

# -------------------- Page configuration --------------------
st.set_page_config(
    page_title="Student Record Management System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = Path(__file__).with_name("student_records.db")

# -------------------- Styling --------------------
st.markdown("""
<style>
    .stApp { background: #f5f7fb; }
    [data-testid="stSidebar"] { background: #102a43; }
    [data-testid="stSidebar"] * { color: #ffffff !important; }
    .main-title { color: #102a43; font-size: 2.1rem; font-weight: 800; margin-bottom: 0; }
    .sub-title { color: #627d98; margin-top: 4px; margin-bottom: 22px; }
    div[data-testid="stMetric"] {
        background: white; padding: 18px; border-radius: 14px;
        border: 1px solid #e6edf5; box-shadow: 0 3px 12px rgba(16,42,67,.05);
    }
    div.stButton > button, div.stFormSubmitButton > button {
        border-radius: 9px; font-weight: 600; min-height: 2.6rem;
    }
    .panel {
        background: white; border: 1px solid #e6edf5; padding: 18px;
        border-radius: 14px; margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- Database functions --------------------
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                gender TEXT,
                course TEXT,
                department TEXT,
                semester INTEGER,
                cgpa REAL,
                address TEXT,
                admission_date TEXT
            )
        """)
        conn.commit()

def add_student(data):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO students
            (roll_no, name, email, phone, gender, course, department,
             semester, cgpa, address, admission_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, data)
        conn.commit()

def fetch_students():
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM students ORDER BY student_id DESC", conn)

def fetch_student_by_roll(roll_no):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE roll_no = ?", (roll_no,)
        ).fetchone()
        return row

def update_student(student_id, data):
    with get_connection() as conn:
        conn.execute("""
            UPDATE students SET
                roll_no=?, name=?, email=?, phone=?, gender=?, course=?,
                department=?, semester=?, cgpa=?, address=?, admission_date=?
            WHERE student_id=?
        """, (*data, student_id))
        conn.commit()

def delete_student(student_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
        conn.commit()

init_db()

# -------------------- Helpers --------------------
def student_form(prefix, existing=None):
    existing = existing or {}
    with st.form(f"{prefix}_form"):
        c1, c2 = st.columns(2)
        with c1:
            roll_no = st.text_input("Roll Number *", value=existing.get("roll_no", ""))
            name = st.text_input("Full Name *", value=existing.get("name", ""))
            email = st.text_input("Email", value=existing.get("email", ""))
            phone = st.text_input("Phone", value=existing.get("phone", ""))
            gender = st.selectbox(
                "Gender", ["Prefer not to say", "Male", "Female", "Other"],
                index=["Prefer not to say", "Male", "Female", "Other"].index(
                    existing.get("gender", "Prefer not to say")
                    if existing.get("gender", "Prefer not to say") in
                    ["Prefer not to say", "Male", "Female", "Other"] else "Prefer not to say"
                )
            )
        with c2:
            course = st.text_input("Course", value=existing.get("course", ""))
            department = st.text_input("Department", value=existing.get("department", ""))
            semester = st.number_input("Semester", min_value=1, max_value=12,
                                       value=int(existing.get("semester") or 1))
            cgpa = st.number_input("CGPA", min_value=0.0, max_value=10.0, step=0.1,
                                   value=float(existing.get("cgpa") or 0.0), format="%.2f")
            admission_date = st.date_input(
                "Admission Date",
                value=pd.to_datetime(existing.get("admission_date")).date()
                if existing.get("admission_date") else pd.Timestamp.today().date()
            )
        address = st.text_area("Address", value=existing.get("address", ""))
        submitted = st.form_submit_button("Save Student", use_container_width=True)
    if submitted:
        if not roll_no.strip() or not name.strip():
            st.error("Roll Number and Full Name are required.")
            return None
        if email.strip() and ("@" not in email or "." not in email.split("@")[-1]):
            st.error("Please enter a valid email address.")
            return None
        return (
            roll_no.strip(), name.strip(), email.strip() or None, phone.strip(),
            gender, course.strip(), department.strip(), int(semester),
            float(cgpa), address.strip(), str(admission_date)
        )
    return None

# -------------------- Sidebar --------------------
with st.sidebar:
    st.markdown("# 🎓 SRMS")
    st.caption("Student Record Management")
    st.markdown("---")
    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Add Student", "View Students", "Update Student",
         "Delete Student", "Search Student", "About System"]
    )
    st.markdown("---")
    st.caption("SQLite database · Local storage")

# -------------------- Header --------------------
st.markdown('<div class="main-title">Student Record Management System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Manage student information efficiently with Streamlit and SQLite3.</div>', unsafe_allow_html=True)

df = fetch_students()

# -------------------- Dashboard --------------------
if page == "Dashboard":
    st.subheader("Dashboard Overview")
    total = len(df)
    departments = int(df["department"].replace("", pd.NA).nunique()) if total else 0
    courses = int(df["course"].replace("", pd.NA).nunique()) if total else 0
    avg_cgpa = float(df["cgpa"].mean()) if total and df["cgpa"].notna().any() else 0.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Students", total)
    m2.metric("Departments", departments)
    m3.metric("Courses", courses)
    m4.metric("Average CGPA", f"{avg_cgpa:.2f}")

    st.markdown("### Student Insights")
    if df.empty:
        st.info("No student records yet. Use **Add Student** to create your first record.")
    else:
        left, right = st.columns(2)
        with left:
            st.markdown("**Students by Department**")
            dept_data = df["department"].replace("", "Not specified").value_counts()
            st.bar_chart(dept_data)
        with right:
            st.markdown("**Students by Semester**")
            sem_data = df["semester"].value_counts().sort_index()
            st.bar_chart(sem_data)
        st.markdown("### Recently Added Students")
        st.dataframe(df[["roll_no", "name", "course", "department", "semester", "cgpa"]].head(5),
                     use_container_width=True, hide_index=True)

# -------------------- Create --------------------
elif page == "Add Student":
    st.subheader("➕ Add New Student")
    st.write("Enter student details below. Fields marked * are required.")
    data = student_form("add")
    if data:
        try:
            add_student(data)
            st.success("Student record added successfully.")
            st.rerun()
        except sqlite3.IntegrityError:
            st.error("Roll number or email already exists. Please use unique values.")
        except sqlite3.Error as e:
            st.error(f"Database error: {e}")

# -------------------- Read --------------------
elif page == "View Students":
    st.subheader("📋 All Student Records")
    if df.empty:
        st.info("No records found. Add a student to get started.")
    else:
        q = st.text_input("Filter records", placeholder="Search by name, roll number, course or department...")
        if q:
            mask = df.astype(str).apply(
                lambda col: col.str.contains(q, case=False, na=False)
            ).any(axis=1)
            shown = df[mask]
        else:
            shown = df
        st.caption(f"Showing {len(shown)} of {len(df)} student(s)")
        st.dataframe(shown, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Download records as CSV",
            data=shown.to_csv(index=False).encode("utf-8"),
            file_name="student_records.csv",
            mime="text/csv"
        )

# -------------------- Update --------------------
elif page == "Update Student":
    st.subheader("✏️ Update Student Record")
    if df.empty:
        st.info("No student records available to update.")
    else:
        roll_options = df["roll_no"].astype(str).tolist()
        selected_roll = st.selectbox("Select student by roll number", roll_options)
        row = fetch_student_by_roll(selected_roll)
        if row:
            keys = ["student_id", "roll_no", "name", "email", "phone", "gender",
                    "course", "department", "semester", "cgpa", "address", "admission_date"]
            existing = dict(zip(keys, row))
            st.markdown("#### Edit student details")
            data = student_form("update", existing)
            if data:
                try:
                    update_student(existing["student_id"], data)
                    st.success("Student record updated successfully.")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("Roll number or email is already assigned to another student.")
                except sqlite3.Error as e:
                    st.error(f"Database error: {e}")

# -------------------- Delete --------------------
elif page == "Delete Student":
    st.subheader("🗑️ Delete Student Record")
    if df.empty:
        st.info("No student records available to delete.")
    else:
        selected_roll = st.selectbox("Select roll number", df["roll_no"].astype(str).tolist())
        row = fetch_student_by_roll(selected_roll)
        if row:
            st.warning("Review the record carefully before deleting it.")
            st.write({
                "Roll Number": row[1], "Name": row[2], "Email": row[3],
                "Course": row[6], "Department": row[7]
            })
            confirm = st.checkbox("I confirm that I want to permanently delete this record.")
            if st.button("Delete Student", type="primary", disabled=not confirm):
                delete_student(row[0])
                st.success("Student record deleted successfully.")
                st.rerun()

# -------------------- Search --------------------
elif page == "Search Student":
    st.subheader("🔎 Search Student")
    query = st.text_input("Enter student name, roll number, email, course or department")
    if query:
        with get_connection() as conn:
            result = pd.read_sql_query("""
                SELECT * FROM students
                WHERE roll_no LIKE ? OR name LIKE ? OR email LIKE ?
                   OR course LIKE ? OR department LIKE ?
                ORDER BY name
            """, conn, params=tuple([f"%{query}%"] * 5))
        if result.empty:
            st.warning("No matching student found.")
        else:
            st.success(f"Found {len(result)} matching record(s).")
            st.dataframe(result, use_container_width=True, hide_index=True)
    else:
        st.caption("Enter a search term to find student records.")

# -------------------- About --------------------
elif page == "About System":
    st.subheader("About the Application")
    st.markdown("""
    <div class="panel">
      <h3>Student Record Management System (SRMS)</h3>
      <p>A college mini-project built with Python, Streamlit and SQLite3.
      It provides a simple interface to create, view, update, delete and search
      student records.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("**Technology used**")
    st.write("- Python – application logic")
    st.write("- Streamlit – interactive web interface")
    st.write("- SQLite3 – local relational database")
    st.write("- Pandas – tabular data display and filtering")
    st.info(f"Database file: `{DB_PATH.name}`")

st.markdown("---")
st.caption("Student Record Management System · Built with Streamlit + SQLite3")
