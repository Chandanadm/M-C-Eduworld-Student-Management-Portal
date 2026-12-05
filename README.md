# 🎓 M&C EduWorld – Student Management Portal

A web-based Student Management Portal developed using **Python Flask and MongoDB** to simplify student information management and academic administration.

## 📌 Project Overview

M&C EduWorld is a student management system designed to manage student records, academic marks, timetables, profiles, and administrative activities through a centralized web application.

The system provides an organized platform for managing student information and accessing academic details efficiently.

## ✨ Features

- **Login System:** User login and session management.
- **Student Registration:** Register students with personal and academic information.
- **Student Management:** View, edit, and delete student records.
- **Marks Management:** Store and manage student subject marks.
- **Marks Card PDF:** Generate downloadable student marks cards in PDF format.
- **Timetable Management:** Add, edit, publish, and manage class timetables.
- **Timetable PDF Upload:** Upload and manage timetable PDF versions.
- **Topper Section:** Identify students based on academic performance.
- **Student Profiles:** View student details and uploaded photographs.
- **Admin Panel:** Manage student records and marks.
- **Payment Module:** Simulated payment processing and payment status tracking.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MongoDB | Database |
| Flask-PyMongo | MongoDB integration |
| HTML5 | Webpage structure |
| CSS3 | Styling and layout |
| JavaScript | Frontend interactions |
| Bootstrap / Custom CSS | Responsive UI |
| ReportLab | PDF generation |
| Werkzeug | File handling |

## 📂 Project Structure

```text
M_C_EduWorld/
│
├── app.py
├── README.md
├── .gitignore
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── register.html
│   ├── marks.html
│   ├── marks_saved.html
│   ├── timetable.html
│   ├── topper.html
│   ├── profile.html
│   ├── admin_panel.html
│   ├── edit_student.html
│   ├── edit_mark.html
│   ├── upload_photo.html
│   ├── settings.html
│   └── payment.html
│
├── static/
│   └── uploads/
│
└── venv/
```

*Note: The structure above represents the main files and templates; adjust it to match your actual project.*

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Chandanadm/M-C-EduWorld-Student-Management-Portal.git
```

### 2. Navigate to the Project

```bash
cd M-C-EduWorld-Student-Management-Portal
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
venv\Scripts\Activate
```

### 5. Install Dependencies

```bash
pip install flask flask-pymongo pymongo werkzeug reportlab
```

### 6. Start MongoDB

Make sure MongoDB is installed and running locally.

The application uses:

```text
mongodb://localhost:27017/student_portal
```

### 7. Run the Application

```bash
python app.py
```

### 8. Open in Browser

```text
http://127.0.0.1:5000
```

## 🗄️ Database

**Database:** MongoDB

**Database Name:** `student_portal`

Collections used include:

- students
- marks
- photos
- timetable
- timetables
- timetable_versions
- payments

## 📄 PDF Generation

The application uses the ReportLab library to generate downloadable student marks cards containing student information and subject-wise marks.

## 💳 Payment Module

The project includes a simulated payment workflow with payment creation, status checking, and success/failure testing. It is a demonstration module and does not represent a live payment gateway integration.

## 🔮 Future Enhancements

- Secure authentication with password hashing.
- Role-based access for administrators and students.
- Improved dashboard analytics.
- Email notifications.
- Integration with a real payment gateway.
- Cloud database deployment.
- Enhanced mobile responsiveness.

## 👩‍💻 Developer

**Chandana D M**

B.Sc. (Hons.) Student

GitHub: [@Chandanadm](https://github.com/Chandanadm)

---

⭐ If you find this project interesting, feel free to explore the repository!