
import os
import json
import uuid
 
import numpy as np
from flask import Flask, render_template, request, jsonify, url_for
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from werkzeug.utils import secure_filename
 
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "aquarium_fish_model.keras")
CLASS_NAMES_PATH = os.path.join(BASE_DIR, "models", "class_names.json")
SPECIES_INFO_PATH = os.path.join(BASE_DIR, "models", "species_info.json")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
IMG_HEIGHT, IMG_WIDTH = 224, 224
IMG_SIZE = (IMG_HEIGHT, IMG_WIDTH)
 
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB
 
# ---------------------------------------------------------------------------
# Load model & class names sekali saja saat server start
# ---------------------------------------------------------------------------
model = None
class_names = []
species_info = {}
 
 
def load_assets():
    global model, class_names, species_info
 
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model tidak ditemukan di '{MODEL_PATH}'.\n"
            f"Taruh file aquarium_fish_model.keras hasil training Colab kamu ke folder 'models/'."
        )
    if not os.path.exists(CLASS_NAMES_PATH):
        raise FileNotFoundError(
            f"class_names.json tidak ditemukan di '{CLASS_NAMES_PATH}'."
        )
 
    with open(CLASS_NAMES_PATH, "r") as f:
        class_names = json.load(f)
 
    if os.path.exists(SPECIES_INFO_PATH):
        with open(SPECIES_INFO_PATH, "r") as f:
            species_info = json.load(f)
 
    print("Memuat model, mohon tunggu...")
    model = load_model(MODEL_PATH)
    print(f"Model siap. {len(class_names)} kelas terdeteksi: {class_names}")
 
 
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
 
 
def predict_image(filepath):
    # PENTING: jangan panggil preprocess_input di sini. Model hasil training
    # sudah punya langkah preprocessing tertanam sebagai layer pertama di
    # dalam arsitekturnya sendiri (lihat notebook Bagian 9). Cukup kasih
    # gambar mentah (nilai piksel 0-255).
    img = image.load_img(filepath, target_size=IMG_SIZE)
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
 
    predictions = model.predict(img_array)[0]
    top_idx = int(np.argmax(predictions))
    confidence = float(predictions[top_idx]) * 100
 
    # Urutkan SEMUA kelas dari confidence tertinggi ke terendah (biar tampilannya
    # kaya di video referensi: semua spesies muncul dengan persentasenya)
    sorted_idx = predictions.argsort()[::-1]
    all_predictions = [
        {"label": class_names[i], "confidence": round(float(predictions[i]) * 100, 2)}
        for i in sorted_idx
    ]
 
    label = class_names[top_idx]
 
    return {
        "label": label,
        "confidence": round(confidence, 2),
        "all_predictions": all_predictions,
        "description": species_info.get(label, "Deskripsi belum tersedia untuk spesies ini."),
    }
 
 
# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")
 
 
@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "Tidak ada file yang diunggah."}), 400
 
    file = request.files["file"]
 
    if file.filename == "":
        return jsonify({"error": "Nama file kosong."}), 400
 
    if not allowed_file(file.filename):
        return jsonify({"error": "Format file harus JPG, JPEG, atau PNG."}), 400
 
    filename = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file.save(filepath)
 
    try:
        result = predict_image(filepath)
    except Exception as e:
        return jsonify({"error": f"Gagal memproses gambar: {str(e)}"}), 500
 
    image_url = url_for("static", filename=f"uploads/{unique_name}")
 
    return jsonify(
        {
            "label": result["label"],
            "confidence": result["confidence"],
            "all_predictions": result["all_predictions"],
            "description": result["description"],
            "image_url": image_url,
        }
    )
 
 
if __name__ == "__main__":
    load_assets()
    app.run(debug=True, host="127.0.0.1", port=5000)