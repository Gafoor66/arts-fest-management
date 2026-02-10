# Kalolsavam Management System - Login Guide

## 🌐 Application URLs

### Main Pages
- **Home Page:** http://127.0.0.1:8000/
- **Student Registration:** http://127.0.0.1:8000/register/
- **Login Page:** http://127.0.0.1:8000/login/
- **Leaderboard:** http://127.0.0.1:8000/leaderboard/

### Admin Pages (After Login)
- **Admin Dashboard:** http://127.0.0.1:8000/admin/dashboard/
- **Manage Students:** http://127.0.0.1:8000/admin/students/
- **Manage Events:** http://127.0.0.1:8000/admin/events/
- **Django Admin Panel:** http://127.0.0.1:8000/django-admin/

### User Pages (After Login)
- **User Dashboard:** http://127.0.0.1:8000/user/dashboard/
- **My Results:** http://127.0.0.1:8000/user/results/
- **My Team:** http://127.0.0.1:8000/user/team/

---

## 🔑 Test Accounts

### Administrator Account
- **Username:** `admin`
- **Password:** `admin123`
- **Access:** Full system access

### Student Account
- **Username:** `student`
- **Password:** `student123`
- **Access:** Student view only

---

## 📝 How to Register a New Student

1. Go to: http://127.0.0.1:8000/register/

2. Fill in the form:
   - **Full Name:** Your full name
   - **Username:** Choose a unique username (for login)
   - **Email:** Your email address (must be unique)
   - **Phone:** Your phone number (optional)
   - **Team:** Select a team from dropdown (optional)
   - **Password:** At least 6 characters
   - **Confirm Password:** Re-enter your password

3. Click "Register" button

4. After successful registration, you'll be redirected to login page

5. Login with your username and password

---

## 🚀 Quick Start Guide

### For Students:
1. Visit http://127.0.0.1:8000/
2. Click "Register as Student"
3. Fill registration form
4. Login with your credentials
5. View your dashboard, results, and team

### For Administrators:
1. Visit http://127.0.0.1:8000/login/
2. Login with admin credentials
3. Access admin dashboard
4. Manage students, events, and results

---

## 🛠️ Creating Additional Admin Accounts

Admin accounts cannot self-register. To create a new admin:

### Method 1: Django Admin Panel
1. Login to http://127.0.0.1:8000/django-admin/
2. Go to Users section
3. Click "Add User"
4. Set role to "ADMIN"

### Method 2: Command Line
```bash
python manage.py createsuperuser
```

---

## 📊 System Features

### Student Features:
- ✅ Self-registration
- ✅ View personal results
- ✅ View team performance
- ✅ Check leaderboard
- ✅ Track individual points

### Admin Features:
- ✅ Manage students (add, edit, delete)
- ✅ Manage teams
- ✅ Manage events and items
- ✅ Assign results and points
- ✅ View system statistics
- ✅ Access Django admin panel

---

## ❓ Troubleshooting

### Can't access /admin
- Use http://127.0.0.1:8000/django-admin/ instead
- The URL was changed to avoid conflicts

### Registration not working
- Make sure all required fields are filled
- Password must be at least 6 characters
- Email must be unique
- Username must be unique

### Can't login
- Check username and password are correct
- Make sure you're using the login page: http://127.0.0.1:8000/login/

### Server not running
```bash
python manage.py runserver
```

---

## 📞 Support

For issues or questions, check the server logs or contact the system administrator.

**Server is running at:** http://127.0.0.1:8000/

