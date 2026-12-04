# campus-records-v2
Python And SQLite based Student Management System with CRUD operations
# Campus Records v2.0

A beginner-friendly Student Management System developed using **Python and SQLite** as part of our B.Tech academic project at Galgotias University.

## Features

- Dashboard with student statistics
- Add new student records
- View all registered students
- Update existing student information
- Delete student records
- Search students by roll number, name, branch, or email
- Activity history tracking
- Input validation and error handling
- Persistent data storage using SQLite

## Technologies Used

- Python
- SQLite3
- Regular Expressions
- Python Standard Library

## Project Structure

```text
campus-records-v2/
│
├── main.py
├── students.db       (created automatically)
└── README.md
```

## How to Run

1. Install Python on your computer.
2. Clone this repository:

```bash
git clone https://github.com/YOUR-USERNAME/campus-records-v2.git
```

3. Open the project folder:

```bash
cd campus-records-v2
```

4. Run the application:

```bash
python main.py
```

The SQLite database will be created automatically when the application runs.

## Database

The application uses SQLite with two tables:

- `students` – stores student information.
- `activity_log` – stores records of important operations.

## Contributors

- Rudra Sandilya
- Abhinav Mishra
- Rajnish Patel
- Uday Yaduvanshi

## Institution

**Galgotias University**  
B.Tech – Computer Science

---

*Developed as an academic project to demonstrate basic CRUD operations using Python and SQLite.*
