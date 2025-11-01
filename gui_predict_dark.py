import tensorflow as tf
import numpy as np
from tkinter import Tk, Label, Button, filedialog
from PIL import Image, ImageTk

# Load fixed model
try:
    model = tf.keras.models.load_model("skin_disease_fixed.keras")
    print("✅ Model loaded successfully: skin_disease_fixed.keras")
except Exception as e:
    print("❌ Error loading model:", e)
    exit()

# Disease labels (you can modify if you have your own class list)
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
    img = Image.open(image_path).resize((224, 224))
    img_array = np.array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

# Predict function
def predict_disease():
    global panel
    file_path = filedialog.askopenfilename()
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
    prediction = model.predict(img_array)
    pred_class = np.argmax(prediction)
    confidence = np.max(prediction) * 100

    result_text = f"Disease: {class_names[pred_class]}\nConfidence: {confidence:.2f}%"
    result_label.config(text=result_text)

# Create GUI window
window = Tk()
window.title("🩺 AI Skin Disease Detector")
window.geometry("500x600")
window.configure(bg="#121212")

# Title
Label(window, text="AI Skin Disease Detector", 
      fg="#00FFCC", bg="#121212", 
      font=("Helvetica", 20, "bold")).pack(pady=20)

# Image panel
panel = Label(window, bg="#1E1E1E")
panel.pack(pady=20)

# Prediction button
Button(window, text="📁 Choose Image & Predict", 
       command=predict_disease, 
       bg="#00FFCC", fg="#000000", 
       font=("Helvetica", 14, "bold"), 
       padx=10, pady=5, relief="flat").pack(pady=10)

# Result label
result_label = Label(window, text="Prediction will appear here...",
                     fg="#FFFFFF", bg="#121212", 
                     font=("Helvetica", 14))
result_label.pack(pady=20)

# Run GUI
window.mainloop()
