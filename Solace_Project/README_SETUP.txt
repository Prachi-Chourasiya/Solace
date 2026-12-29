=========================================================
SOLACE PROJECT - READY-TO-RUN DJANGO + MYSQL SETUP
=========================================================

1. CREATE MYSQL DATABASE:
   Open MySQL Workbench or MySQL Command Line and run:
   CREATE DATABASE solace_db;

2. CHECK MYSQL PASSWORD:
   Open `solace_backend/settings.py` (around line 55) and set
   'PASSWORD': 'your_mysql_password' (leave '' if you have no password).

3. INSTALL PACKAGES & RUN MIGRATIONS:
   Open terminal inside this folder and run:
   pip install -r requirements.txt
   python manage.py makemigrations
   python manage.py migrate

4. START THE BACKEND SERVER:
   python manage.py runserver

5. OPEN THE WEBSITE:
   Double-click `Solace_Connected.html` to open it in Chrome/Edge!
   Everything (User Login/Signup, Admin Login/Signup, Patient Records,
   Games Score Saving, Lumos Chat History, and Feedback) is now 100%
   connected and saving directly into your MySQL database!

   Default Admin Login (also works anytime):
   Email: admin@solace.com
   Pass:  admin123
=========================================================
