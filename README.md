# Kalolsavam Management System

A Django-based web application for managing cultural festival (Kalolsavam) events, participants, and scoring.

## Features

- **User Module**: Students can view their individual results, team performance, and leaderboards
- **Administrator Module**: Full CRUD operations for events, students, teams, and results
- **Automatic Score Calculation**: Real-time recalculation of student and team totals
- **Leaderboard System**: Ranked display of students and teams with tie handling
- **Role-Based Access Control**: Separate interfaces for users and administrators
- **Responsive Design**: Mobile-friendly interface using Bootstrap 5

## Technology Stack

- **Backend**: Django 4.2.7
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: Django Templates + Bootstrap 5
- **Testing**: Django TestCase + Hypothesis (property-based testing)
- **Python Version**: 3.8+

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd sahithyotsav
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   Note: If you plan to use PostgreSQL in production, uncomment the `psycopg2-binary` line in `requirements.txt` and install PostgreSQL first.

4. **Configure environment variables**
   
   Copy `.env.example` to `.env` and update the values:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your configuration (optional for development, uses defaults).

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser** (for admin access)
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Open your browser and navigate to: `http://localhost:8000`
   - Admin interface: `http://localhost:8000/admin`

## Project Structure

```
sahithyotsav/
├── kalolsavam/              # Main Django app
│   ├── migrations/          # Database migrations
│   ├── models.py           # Data models
│   ├── views.py            # View functions
│   ├── admin.py            # Admin configuration
│   └── tests.py            # Test cases
├── kalolsavam_project/      # Project settings
│   ├── settings.py         # Django settings
│   ├── urls.py             # URL configuration
│   └── wsgi.py             # WSGI configuration
├── templates/               # HTML templates
│   └── base.html           # Base template
├── static/                  # Static files
│   ├── css/                # Stylesheets
│   ├── js/                 # JavaScript files
│   └── images/             # Images
├── media/                   # User-uploaded files
├── manage.py               # Django management script
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## Development

### Running Tests

```bash
# Run all tests
python manage.py test

# Run tests with coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Generate HTML coverage report
```

### Management Commands

```bash
# Create database migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files (for production)
python manage.py collectstatic

# Run development server
python manage.py runserver
```

## Configuration

### Database Configuration

By default, the project uses SQLite for development. To use PostgreSQL in production:

1. Install PostgreSQL and create a database
2. Uncomment `psycopg2-binary` in `requirements.txt` and install it
3. Update `.env` with PostgreSQL credentials:
   ```
   DB_ENGINE=django.db.backends.postgresql
   DB_NAME=kalolsavam_db
   DB_USER=your_db_user
   DB_PASSWORD=your_db_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

### Environment Variables

See `.env.example` for all available configuration options.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Testing Strategy

The project uses a dual testing approach:

- **Unit Tests**: Verify specific examples, edge cases, and error conditions
- **Property-Based Tests**: Verify universal properties using Hypothesis with randomized test data

All tests should pass before merging code.

## License

This project is licensed under the MIT License.

## Support

For issues, questions, or contributions, please open an issue on the GitHub repository.
