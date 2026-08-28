import os
import tensorflow as tf
import numpy as np
from tkinter import Tk, Label, Button, filedialog, messagebox
from PIL import Image, ImageTk

# Load fixed model
MODEL_FILE = "skin_disease_fixed.keras"
if not os.path.exists(MODEL_FILE):
    MODEL_FILE = "skin_disease_saved.keras"

try:
    import keras
    model = keras.models.load_model(MODEL_FILE, compile=False)
    print(f"✅ Model loaded successfully: {MODEL_FILE}")
except Exception as e:
    print(f"⚠️ Direct load failed, attempting architecture fallback: {e}")
    try:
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
        model = models.Model(inputs=inputs, outputs=outputs)
    except Exception as ex:
        print("❌ Error initializing model:", ex)
        exit()

# Disease labels
class_names = [
    "Acne", 
    "Eczema", 
    "Psoriasis", 
    "Melanoma", 
    "Vitiligo", 
    "Fungal Infection", 
    "Normal Skin"
]

# Preprocess image for prediction
def preprocess_image(image_path):
    img = Image.open(image_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img = img.resize((224, 224), Image.Resampling.LANCZOS)
    img_array = np.array(img, dtype=np.float32)
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

# Predict function
def predict_disease():
    global panel
    file_path = filedialog.askopenfilename(
        title="Select Skin Image",
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.webp *.bmp")]
    )
    if not file_path:
        return

    # Show selected image
    img = Image.open(file_path)
    img = img.resize((300, 300))
    img_tk = ImageTk.PhotoImage(img)
    panel.configure(image=img_tk)
    panel.image = img_tk

    # Prediction
    img_array = preprocess_image(file_path)
    prediction = model.predict(img_array, verbose=0)[0]
    pred_class = int(np.argmax(prediction))
    confidence = float(prediction[pred_class]) * 100

    result_text = f"🩺 Disease: {class_names[pred_class]}\n📊 Confidence: {confidence:.2f}%"
    result_label.config(text=result_text, fg="#00FFCC")

# Create GUI window
window = Tk()
window.title("🩺 AI Skin Disease Detector — Classic GUI")
window.geometry("520x640")
window.configure(bg="#121212")

# Title
Label(window, text="AI Skin Disease Detector", 
      fg="#00FFCC", bg="#121212", 
      font=("Helvetica", 20, "bold")).pack(pady=15)

# Subtitle
Label(window, text="MobileNetV2 Transfer Learning Model", 
      fg="#888888", bg="#121212", 
      font=("Helvetica", 10)).pack()

# Image panel
panel = Label(window, bg="#1E1E1E", width=38, height=16)
panel.pack(pady=15)

# Prediction button
Button(window, text="📁 Choose Image & Predict", 
       command=predict_disease, 
       bg="#00FFCC", fg="#000000", 
       font=("Helvetica", 13, "bold"), 
       padx=15, pady=8, relief="flat", cursor="hand2").pack(pady=10)

# Result label
result_label = Label(window, text="Prediction will appear here...",
                     fg="#FFFFFF", bg="#121212", 
                     font=("Helvetica", 13))
result_label.pack(pady=15)

# Web App Promo Note
Label(window, text="💡 Tip: Run 'py app.py' for the full Modern Web Dashboard!", 
      fg="#00bbff", bg="#121212", 
      font=("Helvetica", 9, "italic")).pack(side="bottom", pady=10)

# Run GUI
if __name__ == "__main__":
    window.mainloop()
