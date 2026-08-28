# 🩺 DermaScan AI — Advanced Skin Disease Detection Platform

<div align="center">

[![Live Demo](https://img.shields.io/badge/🚀_LIVE_WEB_APP-CLICK_HERE_TO_TEST-00f2fe?style=for-the-badge&logo=googlechrome&logoColor=black)](https://skindiseasedetection-15t6.onrender.com/)
[![Render Live](https://img.shields.io/badge/Render-Online%20%26%20Live-10b981?style=for-the-badge&logo=render)](https://skindiseasedetection-15t6.onrender.com/)

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.13-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow Lite](https://img.shields.io/badge/TensorFlow-Lite%20Engine-FF6F00?style=flat-square&logo=tensorflow&logoColor=white)](https://tensorflow.org/)
[![Flask](https://img.shields.io/badge/Frontend-Flask%20%2B%20Glassmorphism-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)

### 🌐 **Live Website Link:**  
👉 **[https://skindiseasedetection-15t6.onrender.com/](https://skindiseasedetection-15t6.onrender.com/)** 👈

*An intelligent, neural AI-powered dermatological screening & classification system using MobileNetV2 Deep Learning architecture.*

</div>

---

## 🌟 Overview

**DermaScan AI** is a state-of-the-art Deep Learning system capable of classifying skin lesions across **7 clinical categories** in real-time. Built with a modern **Glassmorphic Cyber-Medical UI**, it features live webcam capture, drag-and-drop analysis, 1-click test benchmarks, and automated printable clinical summary reports.

---

## ✨ Key Features

- 🎨 **Ultra-Modern Glassmorphic UI**: Sleek dark and light theme toggle with glowing medical accents, radial confidence gauges, and micro-animations.
- 📁 **3 Dermal Acquisition Modes**:
  - **Drag & Drop Upload Zone** with animated scanning laser.
  - **Live Webcam Mode** (`getUserMedia`) with skin alignment crosshairs and snapshot capture.
  - **1-Click Clinical Benchmark Library** (Test with real sample photos in 1 click).
- 📊 **Multi-Class Confidence Breakdown**: Real-time animated probability distribution across all 7 disease categories.
- 🩺 **Comprehensive Clinical Knowledge Engine**:
  - Detailed pathology description.
  - Common clinical symptoms list.
  - Recommended precautions & skincare guidelines.
  - Urgency risk indicator & dermatologist follow-up guidance.
- 📄 **Printable Clinical Summary Report**: One-click generation of patient diagnosis summary (Print / PDF ready).
- 🕒 **Session Scan History**: Local gallery of previous scans with instant recall.
- 📖 **Built-in Disease Encyclopedia & AI Model Architecture Visualizer Modals**.

---

## 🧠 Detectable Disease Classes (7 Classes)

| Condition | Category | Severity | Key Indicator |
| :--- | :--- | :--- | :--- |
| **Acne** | Inflammatory / Bacterial | Mild - Moderate | Papules, pustules, comedones |
| **Eczema** | Atopic Dermatitis | Moderate | Dry, itchy, lichenified red skin |
| **Psoriasis** | Autoimmune | Moderate - High | Raised red plaques with silvery scales |
| **Melanoma** | Malignant Neoplasm | Critical / Urgent | Asymmetrical, irregular multi-color mole |
| **Vitiligo** | Autoimmune Pigmentary | Mild - Moderate | Chalky-white depigmented macules |
| **Fungal Infection** | Superficial Mycosis | Moderate (Contagious) | Annular erythematous ring (Tinea) |
| **Normal Skin** | Healthy Cutaneous Tissue | Normal / Healthy | Intact epidermal barrier, even tone |

---

## 🔬 Deep Learning Neural Pipeline

```
[Input Image (224×224×3 RGB)]
          │
          ▼
 [Rescaling Layer (1.0 / 255.0)]
          │
          ▼
 [MobileNetV2 Pre-trained Backbone (1280 Deep Feature Vector)]
          │
          ▼
 [Dense Layer: 256 Units (ReLU Activation)]
          │
          ▼
 [Dropout Layer: Rate = 0.20]
          │
          ▼
 [Dense Output: 7 Units (Softmax Multi-Class Probability)]
```

---

## 🚀 How to Run Locally

### 1. Clone the Repository
```bash
git clone https://github.com/shubham989-9/SkinDiseaseDetection.git
cd SkinDiseaseDetection
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch the Modern Web Dashboard
```bash
python app.py
```
Open your browser at: **`http://127.0.0.1:5000`**

### 4. Launch Desktop GUI (Optional)
```bash
python gui_modern.py
```

---

## 📁 Project Structure

```
SkinDiseaseDetection/
├── app.py                      # Flask Server & AI Inference Engine
├── gui_modern.py               # Modern ttkbootstrap Desktop GUI
├── gui_predict_dark.py         # Classic Tkinter Desktop GUI
├── skin_disease_model.tflite   # Lightweight TFLite Model (2.7 MB)
├── skin_disease_fixed.keras    # Full Keras Neural Model
├── requirements.txt            # Python Dependencies
├── Procfile                    # Render / Cloud Web Service Config
├── Dockerfile                  # Container Deployment Config
├── README.md                   # Documentation
├── static/
│   ├── css/
│   │   └── style.css           # Glassmorphic Medical Design System
│   ├── js/
│   │   └── app.js              # Client Controller, Webcam & Charts
│   └── samples/                # 7 Benchmark Clinical Reference Images
└── templates/
    └── index.html              # Modern Web Application Template
```

---

## ⚠️ Clinical Disclaimer
This application is developed for educational, academic screening, and research purposes. It is not an automated replacement for professional clinical pathology or dermatologist diagnosis.

---

<div align="center">
  <b>Developed by Shubham Ugale</b><br>
  <i>Machine Learning & Neural Diagnostics Project — 2026</i>
</div>
