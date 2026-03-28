📚 Digi Library (Nimit Digi Library)
A Django-based Digital Library Management System developed to automate and streamline traditional library operations such as book management, reservations, and user handling through a simple and interactive web interface.
🚀 Project Overview
Digi Library is designed to digitize library workflows and improve efficiency by reducing manual effort. The system enables users to search, reserve, and manage books online while providing administrators full control over library resources.
This project demonstrates full-stack development skills, including backend logic, database management, and user interface integration.

✨ Key Features
* 🔐 User Authentication & Role-Based Access
      Admin, Librarian, Student/Teacher roles
* 📚 Book Management System
      Add, update, delete books
      Track real-time availability
* 🔍 Search Functionality
      Search by title, author, or category
* 📅 Reservation & Issue System
      Book reservation
      Issue/return tracking
      Due date management
* 🛒 Cart Feature
      Add books before issuing
* ⭐ Feedback System
      Ratings and reviews for books

🛠️ Tech Stack
* Backend: Python, Django
* Frontend: HTML, CSS, JavaScript
* Database: SQLite3
⚙️ How to Run the Project

Follow these steps to run the project locally:

How to Run the Project
1. Clone the Repository
git clone https://github.com/joyalkshajan-leo/digi-library.git
cd digi-library
2. Create Virtual Environment
python -m venv venv
3. Activate Virtual Environment
Windows:
venv\Scripts\activate
Mac/Linux:
source venv/bin/activate
4. Install Dependencies
pip install -r requirements.txt
5. Apply Migrations
python manage.py makemigrations
python manage.py migrate
6. Create Admin User
python manage.py createsuperuser
7. Run Server
python manage.py runserver
8. Open in Browser
http://127.0.0.1:8000/
http://127.0.0.1:8000/admin/
