# Vehicle-Parking-App-V2
A comprehensive Flask-Vue.js multi-user Vehicle Parking Management System with Redis caching, Celery background jobs, and real-time analytics developed as a project for the Modern Application Development II course.

---

### Description

An advanced multi-user web application for efficient vehicle parking management across multiple parking lots. Features role-based dashboards, real-time spot monitoring, automated booking systems, background job processing, and comprehensive analytics. Built with Flask backend, Vue.js frontend, Redis caching, and Celery for asynchronous tasks.

### Features

**Authentication & Authorization**

* **Role-based access control** with Flask-Security
* **Admin** : Pre-configured superuser access
* **Users** : Registration and secure login with token-based authentication

**Admin Capabilities**

* Create, edit, and delete parking lots (only when empty)
* Auto-generate parking spots based on lot capacity
* Real-time monitoring of all parking spot statuses
* User management with blocking/unblocking capabilities
* Comprehensive analytics dashboard with Chart.js visualizations
* View detailed user parking history and behavior

**User Features**

* Secure registration and login system
* Browse available parking lots with real-time availability
* Automatic booking of first available spot
* Real-time duration and cost tracking
* Release spots with automatic cost calculation
* Personal parking history and analytics
* CSV export of parking records

**Advanced Features**

* **Redis Caching** : High-performance data caching with automatic expiration
* **Celery Background Jobs** :
  * Daily email reminders for inactive users
  * Monthly automated reports with detailed analytics
  * Asynchronous CSV export functionality
* **Real-time Updates** : Live duration and cost calculation
* **Email Integration** : MailHog for development email testing
* **Responsive Design** : Bootstrap 5 for mobile and desktop compatibility
* **Interactive Charts** : Dynamic visualizations using Chart.js

**Performance Optimizations**

* Multi-level caching strategy with user-specific cache keys
* Optimized API response times with Redis
* Asynchronous task processing to prevent UI blocking
* Efficient database queries with SQLAlchemy ORM

### Technology Stack

**Backend**

* **Flask** : Lightweight Python web framework
* **Flask-SQLAlchemy** : ORM for database operations
* **Flask-Security** : Authentication and authorization
* **SQLite** : Lightweight database for data persistence
* **Redis** : Caching and message broker
* **Celery** : Asynchronous task processing
* **Flask-Mail** : Email functionality
* **Flask-CORS** : Cross-origin resource sharing

**Frontend**

* **Vue.js 3** : Progressive JavaScript framework
* **Vue Router** : Client-side routing
* **Vuex** : State management
* **Bootstrap 5** : Responsive CSS framework
* **Chart.js** : Interactive data visualizations
* **Axios** : HTTP client for API requests

### Setup Instructions

Prerequisites

* Python
* Node.js
* Redis Server
* Mailhog

1. Clone the repository

   * git clone https://github.com/21f3001076/Vehicle-Parking-App-V2.git
   * cd Vehicle-Parking-App-V2
2. Backend Setup (setup virtual environment)

   * python -m venv venv
   * venv\Scripts\activate
   * pip install -r requirements.txt
3. Frontend setup (node modules install) (terminal 3)

   * cd frontend
   * npm install
4. Start of application

   * Terminal 1 (Redis Server) : redis-server --port 6380
   * Terminal 2 (Backend Server) : python app.py
   * Terminal 3 (Frontend Server) : npm run dev
   * Terminal 4 (Celery Worker) : celery -A app.celery worker --loglevel=info --pool=solo
   * Terminal 5 (Celery Beat Scheduler) : celery -A app.celery beat --loglevel=info
   * Terminal 6 (MailHog) : mailhog
5. Access the application

   * Frontend : [http://localhost:5173](http://localhost:5173)
   * Backend API : [http://localhost:5000](http://localhost:5000)
   * MailHog Interface : [http://localhost:8025](http://localhost:8025)
6. Test The application, Admin Credentials defined in Initial_data.py

### Database Schema

**Core Models**

* **User** : User authentication and profile information
* **Role** : User roles (admin, user) with Flask-Security
* **ParkingLot** : Parking facility details and configuration
* **ParkingSpot** : Individual parking spaces within lots
* **Reservation** : Booking records with timestamps and costs

### Author

* Lakshay
* Roll No: 21f3001076
* Email: [21f3001076@ds.study.iitm.ac.in](mailto:21f3001076@ds.study.iitm.ac.in)
