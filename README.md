# Student Management System: Database-Driven CRUD Application with Flask

Task 3 of the Python Full Stack Web Development internship at Maincrafts Technology.

This project extends [Task 2: User Authentication System](https://github.com/MelindaJanice/python-fullstack-task2) by adding a student CRUD module that only logged-in users can use.

## Features
- Add a new student (Create)
- View all students with search (Read)
- Edit student details (Update)
- Delete a student (Delete)
- Access restricted to logged-in users only
- Registration, login with hashed passwords, change password and logout
- Duplicate email checks, input validation and custom error pages
- Dashboard with the total count and recently added students

## CRUD Flow
1. **Create:** the `/add-student` form sends a POST request. Flask validates the data and inserts it into the `students` table with a parameterized INSERT query.
2. **Read:** the `/students` route runs a SELECT query and Jinja2 shows every record in a table.
3. **Update:** the `/edit/<id>` route loads the student into a pre-filled form and saves the changes with an UPDATE query.
4. **Delete:** the `/delete/<id>` route accepts only POST requests and removes the record with a DELETE query, after a confirmation popup.
5. **Security:** every CRUD route uses a `login_required` check. A visitor without a session is redirected to `/login`.

## Technologies Used
- Backend: Python, Flask
- Frontend: HTML, CSS
- Database: SQLite
- Security: Flask sessions, Werkzeug password hashing

## Database
- `users` (id, username UNIQUE, password hashed)
- `students` (id, name, email, course)

## Project Structure
```
python-fullstack-task3/
├── app.py
├── init_db.py
├── database.db
├── README.md
├── templates/
│   ├── _nav.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── add_student.html
│   ├── students.html
│   ├── edit_student.html
│   ├── change_password.html
│   └── error.html
└── static/
    └── style.css
```

## How to Run
1. `pip install flask werkzeug`
2. `python init_db.py`
3. `python app.py`
4. After running `app.py`, open http://127.0.0.1:5000/register in the browser, create an account and log in.