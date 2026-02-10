# Arts Fest Management System - Deployment Guide

This guide covers deploying your Django application to various platforms.

## Prerequisites

- Git repository with your code
- Python 3.13.7
- PostgreSQL database (for production)

## Deployment Options

### Option 1: Render (Recommended - Free Tier Available)

1. **Create a Render Account**
   - Go to https://render.com and sign up
   - Connect your GitHub/GitLab account

2. **Create a PostgreSQL Database**
   - Click "New +" → "PostgreSQL"
   - Name: `kalolsavam-db`
   - Select free tier
   - Click "Create Database"
   - Copy the "Internal Database URL" for later

3. **Create a Web Service**
   - Click "New +" → "Web Service"
   - Connect your repository
   - Configure:
     - **Name**: `kalolsavam-app`
     - **Environment**: `Python 3`
     - **Build Command**: `./build.sh`
     - **Start Command**: `gunicorn kalolsavam_project.wsgi:application`
     - **Instance Type**: Free

4. **Set Environment Variables**
   In the Render dashboard, add these environment variables:
   ```
   SECRET_KEY=your-random-secret-key-here
   DEBUG=False
   ALLOWED_HOSTS=your-app-name.onrender.com
   DATABASE_URL=<paste-internal-database-url-from-step-2>
   ```

5. **Deploy**
   - Click "Create Web Service"
   - Render will automatically deploy your app
   - Wait for build to complete (5-10 minutes)

6. **Create Admin User**
   - Go to Shell tab in Render dashboard
   - Run: `python manage.py createsuperuser`
   - Follow prompts to create admin account

7. **Access Your App**
   - Your app will be available at: `https://your-app-name.onrender.com`
   - Admin panel: `https://your-app-name.onrender.com/admin`

---

### Option 2: Railway (Easy Deployment)

1. **Create Railway Account**
   - Go to https://railway.app and sign up
   - Connect your GitHub account

2. **Deploy from GitHub**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

3. **Add PostgreSQL**
   - Click "New" → "Database" → "Add PostgreSQL"
   - Railway automatically connects it

4. **Set Environment Variables**
   - Click on your service
   - Go to "Variables" tab
   - Add:
     ```
     SECRET_KEY=your-random-secret-key-here
     DEBUG=False
     ALLOWED_HOSTS=${{RAILWAY_PUBLIC_DOMAIN}}
     ```

5. **Deploy**
   - Railway automatically deploys
   - Get your URL from the "Settings" tab

6. **Run Migrations & Create Admin**
   - In Railway dashboard, open terminal
   - Run: `python manage.py migrate`
   - Run: `python manage.py createsuperuser`

---

### Option 3: PythonAnywhere (Good for Beginners)

1. **Create PythonAnywhere Account**
   - Go to https://www.pythonanywhere.com
   - Sign up for free account

2. **Upload Your Code**
   - Open a Bash console
   - Clone your repository:
     ```bash
     git clone https://github.com/yourusername/your-repo.git
     cd your-repo
     ```

3. **Create Virtual Environment**
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 kalolsavam-env
   pip install -r requirements.txt
   ```

4. **Configure Web App**
   - Go to "Web" tab
   - Click "Add a new web app"
   - Choose "Manual configuration"
   - Select Python 3.10

5. **Set Up WSGI File**
   - Click on WSGI configuration file
   - Replace content with:
     ```python
     import os
     import sys
     
     path = '/home/yourusername/your-repo'
     if path not in sys.path:
         sys.path.append(path)
     
     os.environ['DJANGO_SETTINGS_MODULE'] = 'kalolsavam_project.settings'
     
     from django.core.wsgi import get_wsgi_application
     application = get_wsgi_application()
     ```

6. **Configure Static Files**
   - In Web tab, set:
     - URL: `/static/`
     - Directory: `/home/yourusername/your-repo/staticfiles/`

7. **Set Environment Variables**
   - In Web tab, go to "Environment variables"
   - Add your variables from `.env.example`

8. **Run Setup Commands**
   ```bash
   python manage.py collectstatic
   python manage.py migrate
   python manage.py createsuperuser
   ```

9. **Reload Web App**
   - Click "Reload" button in Web tab

---

## Environment Variables Reference

Required environment variables for production:

```bash
# Security
SECRET_KEY=your-very-long-random-secret-key-change-this
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database (PostgreSQL)
DB_ENGINE=django.db.backends.postgresql
DB_NAME=kalolsavam_db
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=your_db_host
DB_PORT=5432
```

### Generate a Secret Key

Run this in Python:
```python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

Or use this online: https://djecrety.ir/

---

## Post-Deployment Checklist

- [ ] Database migrations applied
- [ ] Static files collected
- [ ] Admin user created
- [ ] DEBUG=False in production
- [ ] SECRET_KEY is unique and secure
- [ ] ALLOWED_HOSTS configured correctly
- [ ] Database backups configured
- [ ] SSL/HTTPS enabled (most platforms do this automatically)

---

## Troubleshooting

### Static Files Not Loading
```bash
python manage.py collectstatic --clear --no-input
```

### Database Connection Issues
- Verify DATABASE_URL or DB_* variables are correct
- Check database is running and accessible
- Ensure database user has proper permissions

### 500 Internal Server Error
- Check logs in your platform's dashboard
- Verify all environment variables are set
- Ensure DEBUG=False and ALLOWED_HOSTS includes your domain

### Admin Can't Login
```bash
python manage.py createsuperuser
# Or reset password:
python manage.py changepassword admin
```

---

## Updating Your Deployment

1. Push changes to GitHub
2. Most platforms auto-deploy on push
3. If manual deployment needed:
   ```bash
   git pull origin main
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py collectstatic --no-input
   # Restart your web service
   ```

---

## Support

For platform-specific issues:
- Render: https://render.com/docs
- Railway: https://docs.railway.app
- PythonAnywhere: https://help.pythonanywhere.com

For Django issues:
- Django Docs: https://docs.djangoproject.com
