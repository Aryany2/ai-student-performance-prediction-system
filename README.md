# AI-Driven Student Performance Prediction System

A full-stack application leveraging Machine Learning to predict student performance, featuring a modern React frontend and a robust FastAPI backend.

## Tech Stack
- **Frontend**: React.js, Tailwind CSS, Recharts, Vite
- **Backend**: FastAPI, SQLAlchemy, scikit-learn, Pandas
- **Database**: MySQL

## Prerequisites
- Node.js (v18+)
- Python (3.9+)
- MySQL Server

## Setup Instructions

### 1. Database Setup
1. Create a MySQL database named `student_performance_db`.
2. Import the `database/schema.sql` file into your MySQL database to create the required tables and the default admin user.
   ```sql
   mysql -u root -p < database/schema.sql
   ```
3. Default admin credentials:
   - Username: `admin`
   - Password: `admin123`

*(Note: If you have a different MySQL username/password, update the `SQLALCHEMY_DATABASE_URL` in `server/database.py`)*

### 2. Backend & Model Setup
1. Open a terminal in the root directory.
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Generate synthetic data and train the AI models:
   ```bash
   cd model
   python train_model.py
   cd ..
   ```
5. Start the FastAPI server:
   ```bash
   cd server
   uvicorn main:app --reload --port 8000
   ```
The backend API will be available at `http://localhost:8000`. Swagger UI is at `http://localhost:8000/docs`.

### 3. Frontend Setup
1. Open a new terminal in the root directory.
2. Navigate to the client directory and install dependencies:
   ```bash
   cd client
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
The frontend will be available at `http://localhost:3000` (or whichever port Vite defaults to).

## Features
- **AI Prediction**: Uses a trained Machine Learning model to predict student performance based on 15+ features.
- **Analytics Dashboard**: Interactive charts visualizing performance distributions, average attendance, and marks.
- **Student Management**: CRUD operations for managing student records.
- **Role-based Auth**: Secure JWT authentication for Admin and other roles.
- **Modern UI**: Clean, responsive, and intuitive interface with glassmorphism touches and Tailwind CSS.
