# 🩺 DermaScan AI — Advanced Skin Disease Detection System

[![Python 3.13](https://img.shields.io/badge/Python-3.13%2B-blue.svg)](https://www.python.org/)
[![TensorFlow 2.x](https://img.shields.io/badge/TensorFlow-2.x-orange.svg)](https://tensorflow.org/)
[![Keras 3](https://img.shields.io/badge/Keras-3.x-red.svg)](https://keras.io/)
[![Flask Web App](https://img.shields.io/badge/Frontend-Flask%20%2B%20Glassmorphism-cyan.svg)](http://127.0.0.1:5000)

An intelligent, state-of-the-art **Dermatological Screening & Classification System** powered by Deep Learning (**MobileNetV2 Transfer Learning**). The system analyzes high-resolution dermal photographs to classify skin lesions into 7 distinct disease categories with real-time confidence scores and comprehensive clinical guidance.

---

## 🌟 Key Features

### 🖥️ 1. Ultra-Modern Web Application (`app.py`)
- **🎨 Glassmorphic Cyber-Medical UI**: Sleek dark/light theme switchable interface with luminous medical accents and fluid micro-animations.
- **📁 Multi-Modal Input**:
  - Drag-and-drop file uploader with animated radar scan laser effect.
  - **Live Webcam Capture** with crosshair targeting box.
  - **1-Click Clinical Benchmark Samples** (Acne, Eczema, Melanoma, Psoriasis, Vitiligo, Fungal Infection, Normal Skin).
- **📊 Real-time AI Diagnostics**:
  - Animated SVG radial confidence gauge.
  - Multi-class probability breakdown across all 7 disease categories.
- **🩺 Clinical Knowledge Engine**:
  - Detailed condition description and pathology.
  - Symptom breakdown and clinical precautions.
  - Urgency risk indicator and doctor consultation guidance.
- **📄 Printable Clinical Summary Report**: One-click generation of print/PDF ready diagnostic summary.
- **🕒 Local Session Scan History**: Keep track of prior scans and review previous results with instant recall.
- **📖 Built-in Disease Encyclopedia & Model Architecture Visualizer**.

### 💻 2. Modern Desktop GUI (`gui_modern.py`)
- Standalone desktop client built using `ttkbootstrap` with dark medical styling.
- Real-time progress bars, image preview canvas, and tabbed clinical insights.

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

## 🔬 Model Architecture & Neural Pipeline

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

## 🚀 Quick Start Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Modern Web Dashboard (Recommended)
```bash
py app.py
```
Open your browser and navigate to: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

### 3. Run the Modern Desktop GUI
```bash
py gui_modern.py
```

### 4. Run the Classic Desktop GUI
```bash
py gui_predict_dark.py
```

---

## 📁 Project Structure

```
SkinDiseaseDetection/
├── app.py                      # Flask Web Application Server & API
├── gui_modern.py               # Modern ttkbootstrap Desktop GUI
├── gui_predict_dark.py         # Classic Tkinter GUI
├── skin_disease_fixed.keras    # Optimized Deep Learning Model (MobileNetV2)
├── requirements.txt            # Python Dependencies
├── README.md                   # Documentation
├── static/
│   ├── css/
│   │   └── style.css           # Glassmorphic Medical Design System
│   ├── js/
│   │   └── app.js              # Client controller, webcam & animations
│   └── samples/                # Benchmark test images for 1-click evaluation
│       ├── acne.jpg
│       ├── eczema.jpg
│       ├── fungal.jpg
│       ├── melanoma.jpg
│       ├── normal.jpg
│       ├── psoriasis.jpg
│       └── vitiligo.jpg
└── templates/
    └── index.html              # Modern Web Dashboard Template
```

---

## 👨‍💻 Developed By
**Shubham Ugale**  
*Machine Learning & Neural Diagnostics Project — 2026*
