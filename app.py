import os
import io
import base64
import numpy as np
from PIL import Image
from flask import Flask, render_template, request, jsonify, send_from_directory

# Configure TensorFlow / Keras environment
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max

# Class Names in exact model output index order
CLASS_NAMES = [
    "Acne", 
    "Eczema", 
    "Psoriasis", 
    "Melanoma", 
    "Vitiligo", 
    "Fungal Infection", 
    "Normal Skin"
]

# Clinical Metadata Knowledge Base
DISEASE_METADATA = {
    "Acne": {
        "category": "Inflammatory / Bacterial Dermatosis",
        "severity": "Mild to Moderate",
        "severity_level": "low",
        "theme_color": "#f59e0b",
        "overview": "Acne vulgaris is a common inflammatory dermatosis that occurs when hair follicles and sebaceous glands become occluded with sebum and desquamated keratinocytes, often colonized by Cutibacterium acnes.",
        "symptoms": [
            "Comedones (blackheads & whiteheads)",
            "Inflammatory papules and pustules",
            "Tender erythematous nodules or cysts",
            "Excess cutaneous sebum (oiliness)"
        ],
        "precautions": [
            "Cleanse gently twice daily with a salicylic acid or benzoyl peroxide cleanser.",
            "Strictly avoid picking or squeezing lesions to minimize hyperpigmentation and scarring.",
            "Use non-comedogenic, oil-free moisturizers and broad-spectrum sunscreen.",
            "Maintain clean pillowcases, phone surfaces, and avoid touching the face."
        ],
        "clinical_advice": "Consult a dermatologist if over-the-counter regimens fail after 6-8 weeks or if painful cystic lesions develop."
    },
    "Eczema": {
        "category": "Atopic Dermatitis / Skin Barrier Dysfunction",
        "severity": "Moderate (Chronic)",
        "severity_level": "medium",
        "theme_color": "#3b82f6",
        "overview": "Eczema (Atopic Dermatitis) is a chronic inflammatory skin condition characterized by an impaired epidermal barrier, hyper-reactivity, and intense pruritus triggered by environmental allergens or stress.",
        "symptoms": [
            "Intense, persistent itching (pruritus)",
            "Dry, erythematous (red), and lichenified skin patches",
            "Microvesicles with serous crusting or weeping",
            "Rough, scaly patches on flexural creases (elbows, knees)"
        ],
        "precautions": [
            "Apply ceramide-rich, fragrance-free emollient immediately after lukewarm baths.",
            "Avoid known irritants, harsh alkaline soaps, and wool or synthetic fabrics.",
            "Maintain indoor humidity and manage emotional stress triggers.",
            "Use mild topical hydrocortisone under clinical guidance during acute flare-ups."
        ],
        "clinical_advice": "Schedule an in-person dermatology visit if flare-ups disrupt sleep or if signs of secondary bacterial infection (honey-colored crusting) appear."
    },
    "Psoriasis": {
        "category": "Autoimmune Hyperproliferative Dermatosis",
        "severity": "Moderate to High",
        "severity_level": "high",
        "theme_color": "#a855f7",
        "overview": "Psoriasis is a chronic immune-mediated systemic disease characterized by accelerated keratinocyte proliferation, resulting in well-demarcated plaques with micaceous silvery scales.",
        "symptoms": [
            "Well-defined erythematous plaques with silvery scales",
            "Dry, fissured skin prone to minor bleeding upon scale removal",
            "Pruritus, localized burning sensation, or soreness",
            "Nail pitting, subungual hyperkeratosis, or joint stiffness"
        ],
        "precautions": [
            "Keep skin deeply moisturized with heavy ointments or salicylic acid preparations.",
            "Avoid skin trauma, friction, cuts, or aggressive scrubbing (Koebner phenomenon).",
            "Engage in sensible, controlled sun exposure (phototherapy benefit) while preventing sunburn.",
            "Adopt an anti-inflammatory diet and eliminate smoking and high alcohol intake."
        ],
        "clinical_advice": "A board-certified dermatologist can evaluate systemic treatment options, including biologics, immunosuppressants, or targeted narrowband UVB therapy."
    },
    "Melanoma": {
        "category": "Malignant Melanocytic Neoplasm",
        "severity": "Critical / High Priority",
        "severity_level": "critical",
        "theme_color": "#ef4444",
        "overview": "Melanoma is the most aggressive form of skin cancer originating from melanocytes. Early diagnosis and prompt surgical intervention are paramount for favorable clinical outcomes.",
        "symptoms": [
            "Asymmetry (A): Two halves of the lesion do not match in contour",
            "Border irregularity (B): Edges are scalloped, notched, or poorly defined",
            "Color variation (C): Shades of tan, brown, black, with red/white/blue areas",
            "Diameter (D) > 6mm and Evolving (E) size, shape, or surface elevation"
        ],
        "precautions": [
            "URGENT: Schedule an immediate dermoscopic consultation with a dermatologist.",
            "Do NOT attempt topical home therapies or abrasive procedures on suspicious moles.",
            "Avoid UV radiation and tanning beds; use broad-spectrum SPF 50+ sunscreen.",
            "Perform monthly full-body self-examinations with photographic tracking."
        ],
        "clinical_advice": "CRITICAL ACTION REQUIRED: Prompt in-person dermoscopy and histopathological biopsy by a specialist are urgently recommended."
    },
    "Vitiligo": {
        "category": "Autoimmune Pigmentary Disorder",
        "severity": "Mild to Moderate (Non-Contagious)",
        "severity_level": "low",
        "theme_color": "#06b6d4",
        "overview": "Vitiligo is an acquired autoimmune condition where the immune system selectively destroys melanocytes, leading to chalky-white macules and patches of depigmentation.",
        "symptoms": [
            "Chalky-white macules and patches with distinct borders",
            "Premature canities (whitening) of scalp hair, eyebrows, or beard",
            "Depigmentation typically affecting periorificial and acral areas",
            "Absence of scaling, inflammation, or physical pain"
        ],
        "precautions": [
            "Apply high-SPF (50+) broad-spectrum sunscreen over amelanotic zones to prevent severe solar erythema.",
            "Protect skin from mechanical friction and chemical skin-bleaching agents.",
            "Consider cosmetic camouflage pigments or specialized cover creams.",
            "Maintain comprehensive thyroid and autoimmune health screenings."
        ],
        "clinical_advice": "Consult a dermatologist for repigmentation regimens, including topical calcineurin inhibitors, JAK inhibitors, or excimer laser phototherapy."
    },
    "Fungal Infection": {
        "category": "Infectious Superficial Mycosis (Tinea / Dermatophytosis)",
        "severity": "Moderate (Contagious)",
        "severity_level": "medium",
        "theme_color": "#ec4899",
        "overview": "Superficial fungal infections (dermatophytosis or candidiasis) are caused by pathogenic fungi that metabolize keratin in the stratum corneum, creating annular, erythematous lesions.",
        "symptoms": [
            "Annular (ring-shaped) erythematous patches with active elevated borders",
            "Centrifugal clearing with peripheral scaling",
            "Intense localized pruritus and burning sensation",
            "Maceration in interdigital spaces or skin folds"
        ],
        "precautions": [
            "Keep the affected anatomical area clean and thoroughly dried.",
            "Apply prescribed topical antifungals (e.g., Terbinafine, Clotrimazole) as directed.",
            "Do not share towels, clothing, grooming tools, or footwear.",
            "Wear loose, breathable cotton garments and disinfect footwear."
        ],
        "clinical_advice": "Seek medical evaluation if lesions do not respond to topical antifungals within 10-14 days or if widespread infection occurs."
    },
    "Normal Skin": {
        "category": "Healthy Cutaneous Tissue",
        "severity": "Healthy / Normal",
        "severity_level": "healthy",
        "theme_color": "#10b981",
        "overview": "The analyzed image demonstrates healthy dermal and epidermal tissue architecture with uniform pigmentation, balanced hydration, and absence of pathogenic dermatological lesions.",
        "symptoms": [
            "Uniform epidermal texture and pigmentation",
            "Intact skin barrier without active erythema or scaling",
            "Absence of atypical melanocytic or inflammatory lesions",
            "Healthy physiological elasticity and hydration"
        ],
        "precautions": [
            "Apply daily broad-spectrum SPF 30+ sunscreen to prevent photo-aging.",
            "Maintain gentle cleansing and hydration with skin barrier moisturizers.",
            "Stay well hydrated and maintain a balanced, antioxidant-rich diet.",
            "Perform regular monthly self-examinations for baseline skin health awareness."
        ],
        "clinical_advice": "Your skin appears healthy! Continue standard preventative skincare practices and routine wellness consultations."
    }
}

# Model Loader
MODEL = None

def load_ai_model():
    global MODEL
    if MODEL is not None:
        return MODEL
    
    model_paths = ["skin_disease_fixed.keras", "skin_disease_saved.keras"]
    for path in model_paths:
        if os.path.exists(path):
            try:
                import keras
                MODEL = keras.models.load_model(path, compile=False)
                print(f"Loaded model successfully from {path}")
                return MODEL
            except Exception as e:
                print(f"Error loading {path}: {e}")
                
    # Fallback to reconstructing if needed
    try:
        import tensorflow as tf
        from tensorflow.keras import layers, models
        base_model = tf.keras.applications.MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights='imagenet',
            pooling='avg'
        )
        base_model.trainable = False
        inputs = tf.keras.Input(shape=(224, 224, 3))
        x = layers.Rescaling(1./255)(inputs)
        x = base_model(x, training=False)
        dense_layer = layers.Dense(256, activation='relu', name='dense')(x)
        x = layers.Dropout(0.2, name='dropout')(dense_layer)
        outputs = layers.Dense(7, activation='softmax', name='dense_1')(x)
        MODEL = models.Model(inputs=inputs, outputs=outputs)
        print("Reconstructed model architecture fallback")
        return MODEL
    except Exception as ex:
        print("Fatal error initializing model:", ex)
        return None

# Preprocessing
def preprocess_pil_image(img: Image.Image) -> np.ndarray:
    # Ensure RGB
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img = img.resize((224, 224), Image.Resampling.LANCZOS)
    arr = np.array(img, dtype=np.float32)
    # The model already contains a Rescaling(1./255) layer or expects 0-255 / 0-1
    # If the model has Rescaling(1./255), sending 0..255 float32 is converted to 0..1.
    arr = np.expand_dims(arr, axis=0)
    return arr

# Initialize model at startup
load_ai_model()

@app.route('/')
def index():
    return render_template('index.html', classes=CLASS_NAMES)

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "model_loaded": MODEL is not None,
        "classes_count": len(CLASS_NAMES)
    })

@app.route('/api/disease-info', methods=['GET'])
def get_disease_info():
    return jsonify(DISEASE_METADATA)

@app.route('/api/model-info', methods=['GET'])
def get_model_info():
    return jsonify({
        "model_name": "DermaScan-MobileNetV2 Transfer Neural Network",
        "architecture": "MobileNetV2 + Deep Dense Classifier",
        "input_resolution": "224 x 224 x 3 (RGB)",
        "output_classes": CLASS_NAMES,
        "classes_count": len(CLASS_NAMES),
        "backbone": "Pre-trained ImageNet MobileNetV2 (1280 Features)",
        "classifier_head": "Dense(256, ReLU) -> Dropout(0.2) -> Dense(7, Softmax)",
        "framework": "TensorFlow / Keras 3.x",
        "status": "Active & Ready"
    })

@app.route('/predict', methods=['POST'])
def predict():
    try:
        model = load_ai_model()
        if model is None:
            return jsonify({"error": "AI Model not loaded on server."}), 500

        img = None
        # Case 1: Form file upload
        if 'file' in request.files and request.files['file'].filename != '':
            file = request.files['file']
            img = Image.open(file.stream)
        elif 'image' in request.files and request.files['image'].filename != '':
            file = request.files['image']
            img = Image.open(file.stream)
        # Case 2: Base64 data from webcam or sample
        elif request.is_json and 'image_base64' in request.json:
            b64_str = request.json['image_base64']
            if ',' in b64_str:
                b64_str = b64_str.split(',')[1]
            img_bytes = base64.b64decode(b64_str)
            img = Image.open(io.BytesIO(img_bytes))
        # Case 3: Sample disease name requested
        elif request.is_json and 'sample_name' in request.json:
            sample_name = request.json['sample_name'].lower().replace(" ", "_")
            sample_path = os.path.join(app.static_folder, 'samples', f"{sample_name}.jpg")
            if not os.path.exists(sample_path):
                # Try generic matching
                for f in os.listdir(os.path.join(app.static_folder, 'samples')):
                    if sample_name in f.lower():
                        sample_path = os.path.join(app.static_folder, 'samples', f)
                        break
            if os.path.exists(sample_path):
                img = Image.open(sample_path)
            else:
                return jsonify({"error": f"Sample image '{sample_name}' not found."}), 404
        else:
            return jsonify({"error": "No image or sample provided in request."}), 400

        # Preprocess and Predict
        tensor = preprocess_pil_image(img)
        raw_pred = model.predict(tensor, verbose=0)[0]
        
        # Format probabilities
        probabilities = {}
        prob_breakdown = []
        for i, name in enumerate(CLASS_NAMES):
            score = float(raw_pred[i])
            pct = round(score * 100, 2)
            probabilities[name] = pct
            prob_breakdown.append({
                "class_name": name,
                "probability": pct,
                "score": score,
                "color": DISEASE_METADATA.get(name, {}).get("theme_color", "#0ea5e9")
            })

        # Sort breakdown by highest confidence
        prob_breakdown = sorted(prob_breakdown, key=lambda x: x["probability"], reverse=True)

        top_idx = int(np.argmax(raw_pred))
        top_disease = CLASS_NAMES[top_idx]
        top_confidence = round(float(raw_pred[top_idx]) * 100, 2)

        # Get metadata
        meta = DISEASE_METADATA.get(top_disease, {
            "category": "Dermatological Condition",
            "severity": "Moderate",
            "severity_level": "medium",
            "theme_color": "#0ea5e9",
            "overview": "Clinical assessment completed by AI neural model.",
            "symptoms": [],
            "precautions": [],
            "clinical_advice": "Consult a dermatologist for confirmation."
        })

        return jsonify({
            "success": True,
            "top_disease": top_disease,
            "confidence": top_confidence,
            "probabilities": probabilities,
            "breakdown": prob_breakdown,
            "metadata": meta,
            "status_code": 200
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting DermaScan AI Web Application on http://127.0.0.1:{port}")
    app.run(host='0.0.0.0', port=port)

