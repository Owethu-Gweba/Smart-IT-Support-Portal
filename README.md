
# Smart IT Support Portal (Flask Version)

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/doc/)  

[![Flask](https://img.shields.io/badge/Flask-2.0+-lightgrey.svg)](https://flask.palletsprojects.com/)  

[![License: Custom NC](https://img.shields.io/badge/License-Non--Commercial-red.svg)](LICENSE)

[![Build Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)](https://github.com/)  


A **Flask-based Smart IT Support Portal** that allows users to submit, edit, and track IT support tickets while admins manage issues, provide solutions, and monitor system activity. This project demonstrates a full-stack web application with Python Flask, SQL, and HTML templates.


## 🚀 Features

🔹 **User Authentication** – Register, log in, and manage profiles  
🔹 **Ticket Management** – Submit, edit, and view support tickets  
🔹 **Admin Dashboard** – Manage tickets, track statuses, and respond to issues  
🔹 **Role-Based Access** – Separate functionality for users and admins  
🔹 **Database-Driven** – Persistent storage using SQL  
🔹 **Responsive UI** – HTML, CSS, and Bootstrap for a clean interface  


## 🛠️ Tech Stack

| Technology      | Purpose                        |
|-----------------|--------------------------------|
| **Python Flask** | Backend web framework          |
| **SQLite/MySQL** | Database storage               |
| **HTML/CSS/JS**  | Frontend templates             |
| **Bootstrap**    | Responsive design              |
| **Jinja2**       | Template rendering engine      |
| **GitHub**       | Version control & hosting      |


## 📂 Project Structure

SMART_IT_SUPPORT_PORTAL/
│
├── app.py                 # Main Flask application entry point and route handling
├── config.py              # Application configuration file (database URI, secret key, etc.)
├── templates/             # Folder containing all HTML templates for rendering pages
├── static/                # Static assets like CSS, JavaScript, and images
├── config_example.py      # Example configuration file for setup reference
├── diagnostic.py          # Script for diagnosing app health, configurations, or debugging
├── init_db.py             # Script to initialize and set up the database
├── migrate.py             # Script to handle database migrations and schema changes
├── see_user.py            # Script or route logic to view/manage registered users
├── ticket_db_init.sql     # SQL script defining initial database schema and tables
├── requirements.txt       # List of Python dependencies required to run the project
└── README.md              # Documentation file for the project (setup, usage, etc.)



## 🔧 Installation & Setup

1. **Clone the Repository**

   git clone https://github.com/Owethu-Gweba/Smart-IT-Support-Portal


2. **Create a Virtual Environment**

   python -m venv venv
   source venv/bin/activate   # For Mac/Linux
   venv\Scripts\activate      # For Windows


3. **Install Dependencies**

   pip install -r requirements.txt

4. **Set Up the Database**

   flask db upgrade

5. **Run the App**

   flask run

   Visit `http://127.0.0.1:5000` in your browser.

## 🤝 Contributing

Contributions are welcome!

1. Fork this repo
2. Create a feature branch (`git checkout -b feature-name`)
3. Commit changes (`git commit -m "Add feature"`)
4. Push to branch (`git push origin feature-name`)
5. Open a Pull Request


## 📜 License

This project is licensed under the **MIT License**.
See the [LICENSE](LICENSE) file for details.


### 👨‍💻 Author
**Owethu Gweba**
📧 \[gwebaowethu@gmail.com]