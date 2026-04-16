# Maid Hiring Management System

A complete web-based Maid Hiring Management System built with Django, SQLite3, HTML, CSS, and JavaScript.

This project helps customers search and hire maids, allows maids to manage their service requests, and gives admins control over profiles, bookings, payments, feedback, and complaints.

## Technology Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python, Django
- Database: SQLite3
- Operating System: Windows

## Main Modules

### 1. User Management
- User registration
- Login and logout
- Role-based access for customer, maid, and admin
- Profile management with phone and address

### 2. Maid Management
- Add and manage maid details
- Store name, age, gender, skills, experience, contact, salary, availability
- Store ID proof details
- Verification status for admin approval

### 3. Booking Module
- Customers can book maids
- Store booking date, booking time, duration, and status
- Booking status can be updated by maid/admin

### 4. Payment Module
- Payment linked to booking
- Store amount, transaction ID, payment status, and payment date

### 5. Feedback and Rating
- Customers can give ratings and comments after completed bookings
- Average maid rating is updated automatically

### 6. Complaint Module
- Customers can raise complaints
- Admin can update complaint status

### 7. Admin Dashboard
- Manage users, maids, bookings, payments, feedback, and complaints
- View summary statistics and recent activity

## Database Models

- `Profile`
- `Maid`
- `Booking`
- `Payment`
- `Feedback`
- `Complaint`

## Project Structure

```text
Myproject/
├── manage.py
├── db.sqlite3
├── requirements.txt
├── README.md
├── Myproject/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── myapp/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── signals.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── migrations/
│   ├── management/
│   │   └── commands/
│   │       └── seed_demo_data.py
│   └── templates/
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

## Installation Steps

### 1. Open the project folder

```powershell
cd C:\Users\NAKSHTRA\Desktop\projectdemo\Myproject
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Apply migrations

```powershell
python manage.py migrate
```

### 4. Run the development server

```powershell
python manage.py runserver
```

### 5. Open in browser

```text
http://127.0.0.1:8000/
```

## Demo Login Credentials

### Admin
- Username: `admin`
- Password: `Admin@12345`

### Demo Password for Sample Users
- Password: `Demo@12345`

Sample usernames created by the seed command include:
- `customer_demo1`
- `customer_demo2`
- `maid_demo1`
- `maid_demo2`

## Create Demo Data Again

If you want to seed sample records again:

```powershell
python manage.py seed_demo_data
```

## Important Files

- Project settings: `Myproject/settings.py`
- App models: `myapp/models.py`
- Forms: `myapp/forms.py`
- Views: `myapp/views.py`
- URLs: `myapp/urls.py`
- Admin configuration: `myapp/admin.py`
- Static styles: `static/css/style.css`
- JavaScript: `static/js/app.js`

## Features Completed

- Responsive homepage
- Register and login system
- Role-based dashboard
- Maid listing and detail pages
- Booking creation and status tracking
- Payment management
- Feedback and rating
- Complaint submission and admin status update
- Django admin support
- Demo data generator
- Automated tests

## Verification Commands

These commands were used to verify the project:

```powershell
python manage.py check
python manage.py test myapp
python manage.py migrate
```

## Future Enhancements

- Email or SMS notifications
- Online payment gateway integration
- File upload for maid ID proof
- Search filters by city and service type
- Reports export in PDF or Excel
- Mobile-friendly advanced dashboard

## Conclusion

This project provides a complete foundation for a Maid Hiring Management System using Django and SQLite3. It is suitable for academic submission, demonstrations, and further real-world enhancement.
