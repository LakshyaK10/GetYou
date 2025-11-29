A full-stack web application that allows users to upload their selfie and find all matching photos from a gallery using advanced face recognition technology.

Features
User Features

Upload Selfie - Drag & drop or browse to upload your photo
Automatic Face Detection - AI-powered face recognition with 85-95% accuracy
Match Results - See all photos containing your face with similarity scores
Lightbox View - Click to enlarge any result photo
Download Options - Download single image or all matching photos at once
Group Photo Support - Detects and matches multiple faces in photos

Admin Features

Secure Login - Password-protected admin panel
Bulk Upload - Upload multiple photos simultaneously with drag & drop
Auto-Processing - Photos are automatically processed and encoded on upload
Delete Photos - Remove unwanted images from gallery
Face Count Display - See how many faces detected per image (color-coded)
Gallery Management - View all images with file names and statistics

Demo
User Interface
Upload your selfie → AI finds all matching photos → View/Download results
Admin Panel
Login → Upload photos → Auto-processed → Manage gallery
Tech Stack
Frontend

React 18 - UI framework with hooks
React Router v6 - Client-side routing
Axios - HTTP client for API requests
React Dropzone - Drag & drop file upload
CSS3 - Modern responsive styling with animations

Backend

Flask - Lightweight Python web framework
Face Recognition - Face detection and encoding library
dlib - Machine learning toolkit for facial landmarks
OpenCV - Computer vision and image processing
NumPy - Numerical computing
Pillow - Image manipulation

Machine Learning

HOG (Histogram of Oriented Gradients) - Face detection
Face Encodings - 128-dimensional face embeddings
Euclidean Distance - Similarity comparison

Prerequisites

Python 3.8+ (3.10 recommended)
Node.js 14+ and npm
Anaconda (recommended) or Python venv
4GB+ RAM for face processing
Git for version control

Quick Start
1️ Clone the Repository
bashgit clone https://github.com/LakshyaK10/GetYou.git
cd face-recognition-gallery
2️ Backend Setup
Create Anaconda Environment
bashconda create -n face_recognition python=3.10
conda activate face_recognition
Install Dependencies
bashcd backend

# Install core packages via conda
conda install -c conda-forge flask flask-cors pillow numpy opencv cmake dlib

# Install face_recognition and utilities
pip install face-recognition werkzeug python-dotenv gunicorn
Configure Environment
bash# Copy example env file
cp .env.example .env

# Edit .env and set your admin password
# ADMIN_PASSWORD=your_secure_password_here
3️⃣ Frontend Setup
bashcd ../frontend

# Install dependencies
npm install

# Copy example env file
cp .env.example .env

# For development, .env should have:
# REACT_APP_API_URL=http://localhost:5000/api
4️⃣ Run Development Servers
Terminal 1 - Backend:
bashcd backend
conda activate face_recognition
python app.py
Backend runs on http://localhost:5000
Terminal 2 - Frontend:
bashcd frontend
npm start
Frontend runs on http://localhost:3000