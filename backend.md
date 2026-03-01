# Backend Structure

The backend of the VSL (Vietnamese Sign Language) Learning Platform is built using **FastAPI (Python)** and backed by a **PostgreSQL** database. 

It handles API routing, authentication, business logic, machine learning inference (YOLO), and database interactions. Below is a detailed breakdown of the backend structure based on its architecture and directory layout.

## 📂 Directory Structure

```text
backend/
├── main.py                 # FastAPI application entry point, mounts routers and starts server
├── auth/                   # Authentication logic, JWT generation, user/admin login validation
├── courses/                # Endpoints and logic for course navigation and management
├── yolo/                   # YOLO model service, processes incoming frames and returns detections
├── progress/               # Progress tracking logic, stats calculation, and persistence
├── monitor/                # Activity logging and system monitoring endpoints
├── modules/                # Core utilities, database models, schemas, and shared business logic
├── media_uploads/          # Directory serving static reference resources (image/video)
├── seed_courses.py         # Utility script to seed the database with initial courses/lessons
└── load_test.js / etc.     # Utility scripts for load testing and validation
```

## 🧩 Key Modules and Responsibilities

### 1. `main.py`
The entry point of the FastAPI application. It is responsible for application setup, CORS configuration, database initialization, and mounting the various module routers.

### 2. Authentication & Authorization (`auth/`)
Handles all security-related workflows:
- **User/Admin Registration & Login**: Validates credentials against the PostgreSQL `users` table, generating secure JWT tokens.
- **Token Validation**: Provides middleware (`get_current_user`, `get_current_admin`) to protect user and admin endpoints based on the validity of the JWT and role properties (`is_admin`).
- **Activity Logging**: Exposes an endpoint (`POST /auth/log`) to track user activities in the `activity_logs` table.

### 3. Courses Management (`courses/`)
Handles the educational content APIs:
- Provides endpoints for public course discovery (`GET /courses`, `GET /courses/lessons/all`).
- Provides details for course descriptions and ordered lessons.
- Hosts endpoints that allow the Admin Panel to create, update, and manage lesson statuses (publish/draft/archived) and media assignments.

### 4. Practice & Prediction (`yolo/`)
Interfaces with the machine learning capabilities of the system:
- Exposes `POST /yolo/predict` which accepts base64-encoded webcam frames.
- Loads the Ultralytics YOLOv11s model (`fullalphabet_yolo_v11s.pt`) and executes inferences in real-time.
- Returns detection results (bounding boxes, class, and confidence score) back to the frontend for UI feedback.

### 5. Progress Tracking (`progress/`)
Calculates and serves user-specific data metrics:
- Exposes endpoints to record a completed lesson (`POST /progress/lesson/complete`).
- Performs complex database queries to fetch analytical data like practice consistency across days, top practiced lessons, detailed lesson statistics, and course completion percentages (`GET /progress/user/...`).

### 6. Admin Monitor (`monitor/`)
Dedicated logic to serve the Admin dashboard:
- Serves system-wide usage analytics and aggregated statistics.
- Enables superusers to view real-time operations, load metrics, and comprehensive user activity data.

### 7. File Storage (`media_uploads/`)
Hosts static asset files. Uploaded assets (videos or reference images) made via `POST /courses/media/upload` fall into this directory and are statically served to the Next.js frontend to accompany interactive lessons.

## 🚀 Database Approach
The backend connects to PostgreSQL via SQLAlchemy or a similar ORM. It tracks `users`, `courses`, `lessons`, `user_course_enrollments`, `user_lesson_progress`, and `activity_logs`. Relationships are mapped such that every video upload links to lessons, every progress attempt refers uniquely to a user and course, and authorization efficiently relies upon user status checks.
