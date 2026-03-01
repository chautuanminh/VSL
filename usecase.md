# Web Application Use Cases

The VSL (Vietnamese Sign Language) Learning Platform provides independent functionalities structured for normal **Users** (students learning sign language) and **Admins** (system and content managers). Following are the key use cases for each actor in the app.

---

## 👤 User Use Cases

### 1. Registration & Authentication
* **Sign Up:** A new user can register by providing a username, email, and password. The system auto-logs the user in after a successful registration.
* **Log In:** A registered user can authenticate using their email and password.
* **View/Edit Profile:** Users can view their profile and account settings from the dashboard.
**Files Involved:** 
- Frontend: `frontend/app/auth/login/page.tsx`, `frontend/app/auth/signup/page.tsx`
- Backend: `backend/auth/routes.py`

### 2. Course Discovery & Browsing
* **View Courses Directory:** Users can browse a catalogue of all available VSL courses without authentication.
* **View Course Details:** Users can select a course to read its description and explore all associated lessons.
* **Enroll in a Course:** An authenticated user can enroll in a focused course to begin their progress tracking.
**Files Involved:** 
- Frontend: `frontend/app/courses/page.tsx`, `frontend/app/courses/[id]/page.tsx`
- Backend: `backend/courses/routes.py`

### 3. Interactive Practice Sessions
* **Real-time Sign Practice:** The core feature. A user selects a lesson and allows webcam access. The UI displays their live feed alongside the target lesson instructions.
* **Instant ML Feedback:** As the user signs, the browser sends consecutive frames to the backend YOLO model, returning instant inferences painted as bounding boxes over the camera view.
* **Complete Lesson Verification:** When the user accurately duplicates the target sign above a confidence threshold, the UI triggers a success component ("congrats popup") and registers the practice match into the backend.
**Files Involved:** 
- Frontend: `frontend/app/practice/page.tsx`, `frontend/components/camera-feed.tsx`, `frontend/components/congrats-popup.tsx`
- Backend: `backend/yolo/routes.py`

### 4. Progress & Analytics Tracking
* **Personal Dashboard:** A user can view an overarching dashboard indicating which courses they are actively engaged in and the completion rates.
* **Detailed Statistics Visualization:** Users can interpret individual lesson metrics, their accuracy trends iteratively, and the total practice time logged.
* **Consistency Charts:** Users can measure daily, weekly, and monthly consistency of their study habits to ensure steady progress.
**Files Involved:** 
- Frontend: `frontend/app/progress/page.tsx`, `frontend/components/progress-chart.tsx`
- Backend: `backend/progress/routes.py`

---

## 🛡️ Admin Use Cases

### 1. Admin Authentication
* **Secure Login System:** Admins log in via a dedicated admin interface (`/admin/login`).
* **Session Expiry Management:** Admin JWT sessions automatically expire after 24 hours to reinforce security. Access is verified on every admin transition via Next.js layouts.
**Files Involved:** 
- Frontend: `frontend/app/admin/login/page.tsx`
- Backend: `backend/auth/routes.py`

### 2. System Monitoring (Dashboard)
* **View Aggregated Metrics:** The main interface to visualize platform health—amounting metrics on newly registered users, popular courses, overall usage volume, etc.
* **Real-time Activity Logs:** The activity monitor provides trace logs of all platform users interacting with the frontend, detailing logins, lessons completed, etc.
**Files Involved:** 
- Frontend: `frontend/app/admin/dashboard/page.tsx`, `frontend/app/admin/activity/page.tsx`
- Backend: `backend/monitor/routes.py`

### 3. Content Management (Courses & Lessons)
* **Create/Edit Courses:** Admins can define entirely new courses, assign metadata, set educational level boundaries, and detail lesson types.
* **Manage Individual Lessons:** Admins can filter all lessons iteratively (draft/publish/archived). They define constraints and upload reference images or targeted video demonstrations to specific lessons.
* **Exercise Assembly:** Admins have tools available explicitly structured to orchestrate and align practice exercises sequentially.
**Files Involved:** 
- Frontend: `frontend/app/admin/lessons/page.tsx`
- Backend: `backend/courses/routes.py`

### 4. User Base Management
* **List and Search Users:** Admins can view complete rosters of connected user accounts.
* **Filter Profiles:** Admins can drill down users sequentially to review performance levels, platform interaction, and secure status management.
**Files Involved:** 
- Frontend: `frontend/app/admin/users/page.tsx`
- Backend: `backend/auth/routes.py` *(or `backend/monitor/routes.py`)*

### 5. Media Library Management
* **Upload Assets:** An admin effortlessly uploads and links image references or demonstration videos directly mapped securely backend endpoints, preparing dynamic content for user practice tools.
**Files Involved:** 
- Frontend: `frontend/app/admin/media/page.tsx`
- Backend: `backend/courses/routes.py`
