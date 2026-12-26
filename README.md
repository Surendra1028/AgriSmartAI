# 🌱 AgriSmart AI – Smart Agriculture AI Platform

**An AI-powered agriculture platform that helps farmers make smarter farming decisions using Machine Learning and Deep Learning.**

AgriSmart AI is a full-stack web application designed to support farmers in crop selection, plant disease identification and fertilizer guidance. It combines Artificial Intelligence with a simple, farmer-friendly interface to make agricultural insights more accessible.

---

## 🚀 Project Overview

Agriculture plays an important role in our daily lives, but farmers often face challenges such as selecting suitable crops, identifying plant diseases and understanding soil nutrient requirements.

AgriSmart AI addresses these challenges through intelligent prediction systems powered by Machine Learning and Deep Learning.

The platform provides agricultural recommendations based on soil conditions, environmental parameters and plant images. It also includes a farmer-friendly mode for users who may not know technical soil parameters such as NPK and pH.

## ✨ Key Features

### 🌾 1. AI-Based Crop Recommendation
- Recommends suitable crops based on agricultural conditions.
- Uses Nitrogen (N), Phosphorus (P), Potassium (K), temperature, humidity, soil pH and rainfall.
- Implements Random Forest Classification.
- Provides crop prediction results.

### 🍃 2. Plant Disease Detection
- Allows farmers to upload plant leaf images.
- Identifies possible plant diseases using Deep Learning.
- Uses a CNN-based approach with MobileNetV2 transfer learning.
- Provides predicted disease classes and confidence information.
- Includes leaf and fruit disease classification models.

### 🧪 3. Smart Fertilizer Guidance
- Analyzes soil nutrient information.
- Estimates crop-specific target NPK values.
- Identifies possible nutrient deficiencies.
- Uses Random Forest Regression and Classification.
- Provides fertilizer-related guidance based on predicted nutrient requirements.

### 👨‍🌾 4. Farmer-Friendly Mode
- Designed for farmers without technical agricultural knowledge.
- Does not require farmers to manually enter all NPK and pH values.
- Accepts simple information such as soil type, season, land condition and irrigation.
- Uses predefined estimates to generate model inputs.

### 📊 5. Farmer Dashboard
- User-friendly dashboard.
- Displays agricultural prediction results.
- Provides access to previous prediction history.
- Organizes different farming services in one platform.

### 🔐 6. Authentication and Security
- Farmer registration and login.
- Password hashing.
- JWT-based authentication.
- User-specific prediction history.

### 🌐 7. Multilingual Support
- English
- Telugu
- Hindi

---

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Frontend | React.js, Tailwind CSS |
| Backend | Python, Django |
| API | Django REST Framework |
| Database | SQLite, MySQL configuration support |
| Machine Learning | Scikit-learn |
| ML Algorithms | Random Forest Classifier, Random Forest Regressor |
| Deep Learning | TensorFlow, Keras |
| CNN Architecture | MobileNetV2 |
| Image Processing | NumPy |
| API Communication | Axios |
| Model Serialization | Joblib |
| Model Storage | Keras, TensorFlow Lite |

---

## 🏗️ System Architecture

```text
             FARMER / USER
                   |
                   v
           REACT.JS FRONTEND
                   |
              AXIOS API
                   |
                   v
          DJANGO REST FRAMEWORK
                   |
          INPUT VALIDATION
                   |
          +--------+--------+
          |        |        |
          v        v        v
        CROP   FERTILIZER  DISEASE
         ML       ML        DL
          |        |        |
          v        v        v
       RANDOM   RANDOM    MOBILENETV2
       FOREST   FOREST      CNN
          |        |        |
          +--------+--------+
                   |
                   v
             PREDICTION
                   |
                   v
               DATABASE
                   |
                   v
             JSON RESPONSE
                   |
                   v
             REACT DASHBOARD
```

## 📂 Project Structure

```text
AgriSmartAI/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── FarmerPanels.jsx
│   │   ├── api.js
│   │   ├── i18n.js
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── manage.py
│   ├── config/
│   ├── apps/
│   │   ├── accounts/
│   │   ├── predictions/
│   │   │   ├── ml/
│   │   │   ├── services/
│   │   │   ├── migrations/
│   │   │   └── views.py
│   │   └── core/
│   ├── artifacts/
│   ├── data/
│   ├── database/
│   ├── docs/
│   ├── tests/
│   └── requirements.txt
│
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.10 or above
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Surendra1028/AgriSmartAI.git

cd AgriSmartAI
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment on Ubuntu/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the environment variables according to the provided environment example.

Run database migrations:

```bash
python manage.py migrate
```

Start the Django development server:

```bash
python manage.py runserver
```

Backend URL:

```text
http://127.0.0.1:8000/
```

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the React development server:

```bash
npm run dev
```

Open the local URL displayed by Vite in your terminal.

### 4. Machine Learning Models

The project includes separate training scripts for crop recommendation, fertilizer guidance and plant disease detection.

Train the models using the corresponding scripts and configured datasets.

The generated model artifacts are stored in the backend artifacts directory and are loaded by the prediction services.

**Note:** Ensure the required datasets and trained model artifacts are available before using the corresponding prediction modules.

---

## 🔗 Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Farmer registration |
| POST | `/api/v1/auth/login` | Farmer login |
| GET | `/api/v1/auth/me` | Current user information |
| POST | `/api/v1/predict/crop` | Crop recommendation |
| POST | `/api/v1/predict/fertilizer` | Fertilizer guidance |
| POST | `/api/v1/predict/disease` | Plant disease detection |
| GET | `/api/v1/history` | Prediction history |
| GET | `/api/v1/models/status` | Model availability |

---

## 🤖 Machine Learning Implementation

### Crop Recommendation

**Algorithm:** Random Forest Classifier

**Input Features:**
- Nitrogen
- Phosphorus
- Potassium
- Temperature
- Humidity
- Soil pH
- Rainfall

**Model Configuration:**
- 300 decision trees
- 80:20 train-test split
- Median imputation
- Stratified splitting

The recorded evaluation accuracy in the project metrics is approximately 98.86%.

### Fertilizer Guidance

**Algorithms:**
- Random Forest Regressor
- Random Forest Classifier

The regression model estimates target NPK nutrient values, while the classification model evaluates crop suitability based on soil nutrient inputs.

### Plant Disease Detection

**Architecture:** CNN with MobileNetV2 transfer learning

**Framework:** TensorFlow and Keras

The model processes uploaded plant images and predicts the most likely disease category.

---

## 🔄 Application Workflow

1. Farmer registers or logs into the application.
2. Farmer selects an agricultural service.
3. Farmer provides soil information or uploads a plant image.
4. React sends the request to the Django REST API.
5. Django validates the input.
6. The appropriate trained ML/DL model processes the input.
7. The prediction result is returned to Django.
8. Prediction details are stored in the database.
9. React displays the result on the dashboard.

---

## 🎯 Project Objectives

- Apply Artificial Intelligence to real-world agricultural problems.
- Help farmers make informed crop selection decisions.
- Support early identification of possible plant diseases.
- Provide nutrient-based fertilizer guidance.
- Make agricultural technology accessible through a farmer-friendly interface.
- Integrate Machine Learning and Deep Learning into a full-stack web application.

## 🔮 Future Enhancements

- Integration with real-time weather APIs.
- Region-specific crop recommendation models.
- Soil testing report integration.
- Improved disease detection using diverse real-world field images.
- Voice-based interaction for farmers.
- More regional language support.
- Agricultural expert-validated fertilizer recommendations.
- Cloud deployment and scalability improvements.

## ⚠️ Limitations

- Model predictions depend on the quality and coverage of training datasets.
- Farmer-friendly mode uses predefined estimates rather than actual soil measurements.
- Disease predictions should be validated with agricultural expertise.
- Fertilizer guidance is model-based and should not replace laboratory soil testing or expert recommendations.
- Model performance may vary under different geographical and environmental conditions.

## 👨‍💻 Developer

**Surendra Naik**

B.Tech – Computer Science and Engineering

**Areas of Interest:** Artificial Intelligence, Machine Learning, Deep Learning and Full-Stack Development.

- GitHub: [Surendra1028](https://github.com/Surendra1028)

---

## 📜 License

This project is developed for educational and learning purposes. Add an appropriate open-source license before permitting reuse or redistribution.

---

⭐ **If you find this project interesting, consider giving it a star on GitHub!**

**AgriSmart AI – Empowering Farmers with Artificial Intelligence.** 🌱
