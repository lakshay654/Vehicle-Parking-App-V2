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
