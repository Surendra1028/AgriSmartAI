# 🌱 AgriSmart AI – Smart Agriculture AI Platform

An AI-powered Smart Agriculture Platform that combines Machine Learning and Deep Learning to provide intelligent farming solutions. AgriSmart AI helps farmers make better agricultural decisions through crop recommendations,plant disease detection, fertilizer guidance.

## 🚀 Project Overview

Agriculture plays an important role in our economy, but farmers often face challenges in selecting suitable crops, identifying plant diseases, and making effective farming decisions.

AgriSmart AI aims to address these challenges by integrating Artificial Intelligence technologies into a user-friendly web application.

The platform analyzes agricultural and environmental information to provide useful insights and support smarter farming practices.

## ✨ Key Features

### 🌾 1. Crop Recommendation
- Recommends suitable crops based on soil and environmental conditions.
- Uses parameters such as Nitrogen (N), Phosphorus (P), Potassium (K), temperature, humidity, pH, and rainfall.
- Applies Machine Learning techniques to generate crop recommendations.

### 🍃 3. Plant Disease Detection
- Analyzes uploaded plant leaf images.
- Uses Deep Learning and CNN-based image classification.
- Uses the MobileNetV2 architecture for disease classification.

### 🧪 4. Fertilizer Guidance
- Provides fertilizer-related suggestions based on agricultural input parameters.
- Helps farmers make informed fertilizer decisions.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | React.js, Tailwind CSS |
| Backend | FastAPI |
| Machine Learning | Scikit-learn |
| Deep Learning | TensorFlow, Keras |
| CNN Architecture | MobileNetV2 |
| Database | MySQL |


## ⚙️ System Architecture

The application follows a frontend-backend architecture.

1. **User Interface:** Users interact with the application through the React.js frontend.
2. **API Communication:** The frontend sends requests to the FastAPI backend.
3. **Data Processing:** The backend validates and processes user inputs.
4. **ML/DL Prediction:** The relevant trained model processes the inputs and generates predictions.
5. **Database:** MySQL manages application data.
6. **Results:** Prediction results are returned to the frontend and displayed to users.

## 🔄 Application Workflow

```text
          User
            |
            v
      React.js Frontend
            |
            v
       FastAPI Backend
            |
            v
     Input Preprocessing
            |
            v
    Machine Learning /
     Deep Learning
            |
            v
      Prediction Results
            |
            v
       React.js UI
```

## 📂 Project Structure

```text
AgriSmartAI/
│
├── project-final-edit/
│   ├── frontend/
│   ├── backend/
│   ├── models/
│   ├── dataset/
│   └── ...
│
├── README.md
└── .gitignore
```

*Note: Update the folder structure above to match your actual project directories.*

## 💻 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Surendra1028/AgriSmartAI.git
```

### 2. Navigate to the Project

```bash
cd AgriSmartAI
```

### 3. Backend Setup

Navigate to the actual backend directory:

```bash
cd project-final-edit
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment on Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server using the appropriate application entry point:

```bash
uvicorn main:app --reload
```

### 4. Frontend Setup

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

*Note: Adjust directory names, startup commands, and dependency instructions according to the actual project configuration.*

## 🎯 Project Objectives

- Apply Artificial Intelligence to real-world agricultural challenges.
- Help farmers identify suitable crops based on soil and climate conditions.
- Support crop yield estimation using Machine Learning.
- Identify plant diseases through Deep Learning.
- Provide accessible, technology-driven agricultural guidance.

## 🔮 Future Enhancements

- Multilingual support for regional languages.
- Integration of additional agricultural datasets.
- Improved disease detection capabilities.
- Personalized farming recommendations.
- Mobile-friendly application experience.

## 👨‍💻 Developer

**Surendra Naik Mude**

- GitHub: https://github.com/Surendra1028

## 📌 Project

**AgriSmart AI – Smart Agriculture AI Platform**

Developed using Python, Machine Learning, Deep Learning, FastAPI, React.js, and MySQL.

---

⭐ If you find this project interesting, consider giving the repository a star!
