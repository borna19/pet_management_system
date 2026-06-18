# 🐾 Pet Management System

## Project Overview

The Pet Management System is a web-based application developed to manage pet information efficiently. It allows users to add, view, update, and delete pet records through a simple and user-friendly interface.

This project is built using HTML, CSS, Bootstrap, Python (Flask), and MySQL.

---

## Features

- Add New Pet Records
- View Pet Details
- Update Pet Information
- Delete Pet Records
- Search Pet Records
- Responsive Design
- MySQL Database Integration
- Easy-to-Use Dashboard

---

## Technologies Used

- HTML5
- CSS3
- Bootstrap 5
- Python
- Flask
- MySQL

---

## Project Structure

Pet-Management-System/

├── static/

│ ├── css/

│ ├── js/

│ └── images/

├── templates/

│ ├── index.html

│ ├── add_pet.html

│ ├── edit_pet.html

│ ├── view_pet.html

│ └── dashboard.html

├── app.py

├── config.py

├── database.sql

├── requirements.txt

└── README.md

---

## Installation Steps

### 1. Clone the Repository

git clone https://github.com/yourusername/pet-management-system.git

cd pet-management-system

### 2. Create a Virtual Environment

python -m venv venv

### 3. Activate the Virtual Environment

Windows:

venv\Scripts\activate

Linux/Mac:

source venv/bin/activate

### 4. Install Required Packages

pip install -r requirements.txt

### 5. Create MySQL Database

CREATE DATABASE pet_management;

Import the database.sql file into MySQL.

### 6. Configure Database

Update your database credentials in app.py or config.py:

MYSQL_HOST = 'localhost'

MYSQL_USER = 'root'

MYSQL_PASSWORD = 'your_password'

MYSQL_DB = 'pet_management'

### 7. Run the Application

python app.py

---

## Database Fields

- Pet ID
- Pet Name
- Pet Type
- Breed
- Age
- Gender
- Owner Name
- Owner Contact
- Vaccination Status

---

## Future Enhancements

- User Authentication
- Pet Vaccination Reminders
- Appointment Management
- Pet Adoption Module
- Email Notifications
- Report Generation

---

## Author

Developed by: Barnali Bhowmik

---

## License

This project is created for educational and learning purposes. Feel free to modify and improve it as needed.

⭐ If you find this project useful, please give it a star.
