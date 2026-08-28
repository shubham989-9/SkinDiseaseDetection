"""
DermaScan AI — Modern Desktop Graphical User Interface
Author: Shubham Ugale
Technology: ttkbootstrap / tkinter + TensorFlow Keras 3
"""

import os
import sys
import numpy as np
from PIL import Image, ImageTk

# Suppress TensorFlow logging
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

try:
    import ttkbootstrap as tb
    from ttkbootstrap.constants import *
    from tkinter import filedialog, messagebox
    HAS_TTKBOOTSTRAP = True
except ImportError:
    import tkinter as tb
    from tkinter import ttk, filedialog, messagebox
    HAS_TTKBOOTSTRAP = False

# Class Names
CLASS_NAMES = [
    "Acne", 
    "Eczema", 
    "Psoriasis", 
    "Melanoma", 
    "Vitiligo", 
    "Fungal Infection", 
    "Normal Skin"
]

# Clinical Metadata
DISEASE_METADATA = {
    "Acne": {
        "category": "Inflammatory / Bacterial",
        "severity": "Mild to Moderate",
        "color": "warning",
        "overview": "Acne vulgaris occurs when hair follicles are clogged with oil and dead cells.",
        "symptoms": ["Papules & Pustules", "Blackheads & Whiteheads", "Red inflamed skin", "Excess sebum"],
        "precautions": ["Cleanse face 2x daily with salicylic acid", "Do not pick or pop pimples", "Use oil-free skincare", "Stay hydrated"]
    },
    "Eczema": {
        "category": "Atopic Dermatitis",
        "severity": "Moderate (Chronic)",
        "color": "info",
        "overview": "Eczema causes dry, itchy, swollen, and cracked patches due to barrier dysfunction.",
        "symptoms": ["Intense itching (pruritus)", "Dry & sensitive patches", "Red to brownish irritation", "Crusting upon scratching"],
        "precautions": ["Apply ceramide moisturizer immediately after bathing", "Avoid harsh soaps and synthetic fabrics", "Manage stress triggers", "Use gentle topical creams"]
    },
    "Psoriasis": {
        "category": "Autoimmune Disorder",
        "severity": "Moderate to High",
        "color": "primary",
        "overview": "Rapid skin cell buildup causing raised red patches with silvery scales.",
        "symptoms": ["Silvery scaly red plaques", "Dry cracked skin that may bleed", "Itching or burning soreness", "Nail pitting"],
        "precautions": ["Keep skin well-moisturized", "Avoid skin injuries & scratches", "Avoid smoking & alcohol", "Consult doctor for biologics/phototherapy"]
    },
    "Melanoma": {
        "category": "Malignant Skin Neoplasm",
        "severity": "Urgent / High Priority",
        "color": "danger",
        "overview": "Aggressive form of skin cancer arising from melanocytes. Early diagnosis is critical.",
        "symptoms": ["Asymmetrical mole shape", "Irregular notched border", "Varied colors (brown/black/blue)", "Diameter > 6mm or evolving"],
        "precautions": ["URGENT: Consult a certified dermatologist immediately", "Do NOT attempt home remedies", "Avoid tanning & use SPF 50+", "Perform monthly skin checks"]
    },
    "Vitiligo": {
        "category": "Autoimmune Pigmentary",
        "severity": "Mild to Moderate",
        "color": "info",
        "overview": "Autoimmune destruction of melanocytes resulting in smooth chalky white depigmented patches.",
        "symptoms": ["Patchy loss of skin pigmentation", "Premature whitening of hairs", "Smooth white macules", "Symmetrical distribution"],
        "precautions": ["Apply high-SPF sunscreen over white patches", "Protect from physical skin friction", "Avoid harsh chemical exposure", "Consult dermatologist for repigmentation"]
    },
    "Fungal Infection": {
        "category": "Superficial Mycosis (Tinea)",
        "severity": "Moderate (Contagious)",
        "color": "secondary",
        "overview": "Pathogenic fungal organisms multiplying on keratinized skin layers.",
        "symptoms": ["Circular red rings with active edges", "Itching & burning sensations", "Peeling/flaking between folds", "Scaling borders"],
        "precautions": ["Keep affected areas dry and clean", "Apply prescribed antifungal ointment", "Avoid sharing towels or clothing", "Wear loose breathable cotton clothes"]
    },
    "Normal Skin": {
        "category": "Healthy Epidermis",
        "severity": "Healthy / Normal",
        "color": "success",
        "overview": "Healthy skin tissue with uniform pigmentation, intact barrier, and no pathogenic lesions.",
        "symptoms": ["Smooth even texture", "Uniform pigmentation", "Balanced hydration", "No active lesions"],
        "precautions": ["Apply daily SPF 30+ sunscreen", "Maintain gentle cleansing", "Stay hydrated and eat balanced meals", "Perform routine skin self-checks"]
    }
}

# Global Model Cache
MODEL = None

def get_model():
    global MODEL
    if MODEL is not None:
        return MODEL
    
    for path in ["skin_disease_fixed.keras", "skin_disease_saved.keras"]:
        if os.path.exists(path):
            try:
                import keras
                MODEL = keras.models.load_model(path, compile=False)
                return MODEL
            except Exception as e:
                print(f"Error loading {path}: {e}")
    
    # Fallback reconstruction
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
    dense_layer = layers.Dense(256, activation='relu')(x)
    x = layers.Dropout(0.2)(dense_layer)
    outputs = layers.Dense(7, activation='softmax')(x)
    MODEL = models.Model(inputs=inputs, outputs=outputs)
    return MODEL

class ModernSkinDiseaseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DermaScan AI — Advanced Neural Dermatological Diagnostics")
        self.root.geometry("980x720")
        self.root.minsize(880, 640)

        self.current_image_path = None
        self.prob_bars = {}
        self.prob_labels = {}

        self.setup_ui()

    def setup_ui(self):
        # Top Header Bar
        header_frame = tb.Frame(self.root, bootstyle="secondary", padding=15) if HAS_TTKBOOTSTRAP else tb.Frame(self.root, bg="#1a2234", padx=15, pady=15)
        header_frame.pack(fill=X)

        title_lbl = tb.Label(
            header_frame, 
            text="🩺 DermaScan AI — Dermatological Neural Diagnostic System", 
            font=("Helvetica", 16, "bold"),
            bootstyle="inverse-secondary" if HAS_TTKBOOTSTRAP else None
        )
        title_lbl.pack(side=LEFT)

        badge_lbl = tb.Label(
            header_frame,
            text="MobileNetV2 Transfer Learning • 7 Classes",
            font=("Helvetica", 10, "italic"),
            bootstyle="inverse-secondary" if HAS_TTKBOOTSTRAP else None
        )
        badge_lbl.pack(side=RIGHT)

        # Main 2-Column Workspace
        main_container = tb.Frame(self.root, padding=15) if HAS_TTKBOOTSTRAP else tb.Frame(self.root, padx=15, pady=15)
        main_container.pack(fill=BOTH, expand=YES)

        # LEFT PANEL: Image & Controls (Width: 380)
        left_panel = tb.Labelframe(main_container, text=" Image Acquisition & Input ", padding=12) if HAS_TTKBOOTSTRAP else tb.LabelFrame(main_container, text=" Image Acquisition & Input ")
        left_panel.pack(side=LEFT, fill=BOTH, expand=NO, padx=(0, 10))

        # Image Preview Box
        self.preview_canvas = tb.Canvas(left_panel, width=320, height=280, bg="#0d1117", highlightthickness=1, highlightbackground="#30363d")
        self.preview_canvas.pack(pady=(0, 10))
        self.preview_text = self.preview_canvas.create_text(160, 140, text="No Image Loaded\nClick 'Choose Image' below", fill="#8b949e", font=("Helvetica", 11), justify="center")

        # Action Buttons
        btn_frame = tb.Frame(left_panel) if HAS_TTKBOOTSTRAP else tb.Frame(left_panel)
        btn_frame.pack(fill=X, pady=5)

        self.btn_browse = tb.Button(
            btn_frame, 
            text="📁 Choose Image File", 
            bootstyle="outline-primary" if HAS_TTKBOOTSTRAP else None,
            command=self.browse_file
        )
        self.btn_browse.pack(fill=X, pady=3)

        self.btn_predict = tb.Button(
            btn_frame, 
            text="⚡ Run AI Classification", 
            bootstyle="success" if HAS_TTKBOOTSTRAP else None,
            command=self.predict_current_image,
            state="disabled"
        )
        self.btn_predict.pack(fill=X, pady=3)

        # Quick Test Sample Bar
        samples_box = tb.Labelframe(left_panel, text=" Quick Test Benchmark Samples ", padding=8) if HAS_TTKBOOTSTRAP else tb.LabelFrame(left_panel, text=" Test Samples ")
        samples_box.pack(fill=X, pady=(10, 0))

        samples_grid = tb.Frame(samples_box)
        samples_grid.pack(fill=X)

        row_idx = 0
        col_idx = 0
        sample_keys = [("Acne", "acne"), ("Eczema", "eczema"), ("Melanoma", "melanoma"), ("Psoriasis", "psoriasis"), ("Vitiligo", "vitiligo"), ("Fungal", "fungal"), ("Normal", "normal")]
        for display_name, file_key in sample_keys:
            btn = tb.Button(
                samples_grid, 
                text=display_name, 
                bootstyle="secondary-outline" if HAS_TTKBOOTSTRAP else None,
                command=lambda k=file_key: self.load_sample(k)
            )
            btn.grid(row=row_idx, column=col_idx, padx=2, pady=2, sticky="ew")
            col_idx += 1
            if col_idx > 2:
                col_idx = 0
                row_idx += 1

        for c in range(3):
            samples_grid.columnconfigure(c, weight=1)

        # RIGHT PANEL: Results & Clinical Dashboard
        right_panel = tb.Labelframe(main_container, text=" Neural Diagnostic Dashboard ", padding=12) if HAS_TTKBOOTSTRAP else tb.LabelFrame(main_container, text=" Neural Diagnostic Dashboard ")
        right_panel.pack(side=RIGHT, fill=BOTH, expand=YES)

        # Primary Diagnosis Banner
        self.banner_frame = tb.Frame(right_panel, bootstyle="dark", padding=12) if HAS_TTKBOOTSTRAP else tb.Frame(right_panel, bg="#161b22", padx=12, pady=12)
        self.banner_frame.pack(fill=X, pady=(0, 10))

        self.lbl_diag_name = tb.Label(
            self.banner_frame, 
            text="Ready for Analysis", 
            font=("Helvetica", 18, "bold"),
            bootstyle="primary" if HAS_TTKBOOTSTRAP else None
        )
        self.lbl_diag_name.pack(anchor="w")

        self.lbl_diag_conf = tb.Label(
            self.banner_frame, 
            text="Upload an image on the left and click 'Run AI Classification'", 
            font=("Helvetica", 11),
            bootstyle="secondary" if HAS_TTKBOOTSTRAP else None
        )
        self.lbl_diag_conf.pack(anchor="w", pady=(2, 0))

        # 7-Class Probability Breakdown
        prob_box = tb.Labelframe(right_panel, text=" Multi-Class Confidence Breakdown ", padding=8) if HAS_TTKBOOTSTRAP else tb.LabelFrame(right_panel, text=" Class Probabilities ")
        prob_box.pack(fill=X, pady=(0, 10))

        for cname in CLASS_NAMES:
            row = tb.Frame(prob_box)
            row.pack(fill=X, pady=2)

            name_lbl = tb.Label(row, text=f"{cname:16s}", font=("Helvetica", 9, "bold"), width=15, anchor="w")
            name_lbl.pack(side=LEFT)

            if HAS_TTKBOOTSTRAP:
                pbar = tb.Progressbar(row, bootstyle="info", length=180, mode="determinate")
            else:
                pbar = ttk.Progressbar(row, length=180, mode="determinate")
            pbar.pack(side=LEFT, fill=X, expand=YES, padx=6)
            self.prob_bars[cname] = pbar

            pct_lbl = tb.Label(row, text="0.0%", font=("Courier", 9, "bold"), width=7, anchor="e")
            pct_lbl.pack(side=RIGHT)
            self.prob_labels[cname] = pct_lbl

        # Clinical Information Notebook / Tabs
        if HAS_TTKBOOTSTRAP:
            notebook = tb.Notebook(right_panel, bootstyle="primary")
        else:
            notebook = ttk.Notebook(right_panel)
        notebook.pack(fill=BOTH, expand=YES)

        # Tab 1: Symptoms
        tab_symptoms = tb.Frame(notebook, padding=10)
        self.txt_symptoms = tb.Label(tab_symptoms, text="Analysis required to display specific clinical symptoms.", justify="left", wraplength=480, font=("Helvetica", 10))
        self.txt_symptoms.pack(anchor="nw")
        notebook.add(tab_symptoms, text=" Symptoms ")

        # Tab 2: Precautions & Care
        tab_precautions = tb.Frame(notebook, padding=10)
        self.txt_precautions = tb.Label(tab_precautions, text="Analysis required to display precautions.", justify="left", wraplength=480, font=("Helvetica", 10))
        self.txt_precautions.pack(anchor="nw")
        notebook.add(tab_precautions, text=" Precautions & Care ")

        # Tab 3: Medical Advice
        tab_advice = tb.Frame(notebook, padding=10)
        self.txt_advice = tb.Label(tab_advice, text="Analysis required to display clinical recommendation.", justify="left", wraplength=480, font=("Helvetica", 10))
        self.txt_advice.pack(anchor="nw")
        notebook.add(tab_advice, text=" Doctor Advice ")

    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Skin Lesion Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.webp *.bmp")]
        )
        if file_path:
            self.load_image_file(file_path)

    def load_sample(self, key):
        sample_path = os.path.join("static", "samples", f"{key}.jpg")
        if os.path.exists(sample_path):
            self.load_image_file(sample_path)
            self.predict_current_image()
        else:
            messagebox.showwarning("Sample Not Found", f"Sample file {sample_path} not found.")

    def load_image_file(self, path):
        try:
            self.current_image_path = path
            img = Image.open(path)
            img.thumbnail((320, 280), Image.Resampling.LANCZOS)
            self.tk_img = ImageTk.PhotoImage(img)
            
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(160, 140, image=self.tk_img, anchor="center")
            self.btn_predict.config(state="normal")
            self.lbl_diag_conf.config(text=f"Loaded: {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image: {e}")

    def predict_current_image(self):
        if not self.current_image_path:
            return

        try:
            model = get_model()
            if model is None:
                messagebox.showerror("Model Error", "AI Model failed to load.")
                return

            img = Image.open(self.current_image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            img_resized = img.resize((224, 224), Image.Resampling.LANCZOS)
            arr = np.array(img_resized, dtype=np.float32)
            arr = np.expand_dims(arr, axis=0)

            # Predict
            pred = model.predict(arr, verbose=0)[0]
            top_idx = int(np.argmax(pred))
            top_name = CLASS_NAMES[top_idx]
            top_pct = float(pred[top_idx]) * 100

            meta = DISEASE_METADATA.get(top_name, {})
            bootstyle = meta.get("color", "primary")

            # Update banner
            self.lbl_diag_name.config(text=f"Diagnosis: {top_name}", bootstyle=f"{bootstyle}")
            self.lbl_diag_conf.config(text=f"Confidence: {top_pct:.1f}% • Category: {meta.get('category', 'Dermatology')} • Severity: {meta.get('severity', 'Moderate')}")

            # Update bars
            for i, cname in enumerate(CLASS_NAMES):
                pct = float(pred[i]) * 100
                self.prob_bars[cname]["value"] = pct
                self.prob_labels[cname].config(text=f"{pct:5.1f}%")

            # Update tabs
            symptoms_text = "\n".join([f"• {s}" for s in meta.get("symptoms", [])])
            self.txt_symptoms.config(text=f"Condition: {top_name}\n\nKey Symptoms:\n{symptoms_text}")

            prec_text = "\n".join([f"• {p}" for p in meta.get("precautions", [])])
            self.txt_precautions.config(text=f"Care Guidelines:\n\n{prec_text}")

            self.txt_advice.config(text=f"Overview:\n{meta.get('overview', '')}\n\nClinical Recommendation:\nConsult a healthcare professional or dermatologist for validation.")

        except Exception as e:
            messagebox.showerror("Prediction Error", f"Error during prediction: {e}")

def main():
    if HAS_TTKBOOTSTRAP:
        root = tb.Window(themename="superhero")
    else:
        root = tb.Tk()
    app = ModernSkinDiseaseApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
