from flask import Flask, request, jsonify, render_template
import numpy as np
from PIL import Image
import io
from tensorflow import keras

app = Flask(__name__)

model = keras.models.load_model("digit_model1.keras")


# ==============================
# HOME PAGE
# ==============================
@app.route('/')
def home():
    return render_template("index.html")


# ==============================
# PREPROCESS FUNCTION (FOR CNN)
# ==============================
def preprocess_image(image_bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert('L')

    img = img.resize((280, 280))
    img_array = np.array(img)

    # Invert colors
    img_array = 255 - img_array

    # Threshold
    img_array = (img_array > 50) * 255

    # Crop center
    coords = np.column_stack(np.where(img_array > 0))
    if coords.size > 0:
        y_min, x_min = coords.min(axis=0)
        y_max, x_max = coords.max(axis=0)
        img_array = img_array[y_min:y_max, x_min:x_max]

    # Resize to 28x28
    img = Image.fromarray(img_array.astype(np.uint8))
    img = img.resize((28, 28))

    img_array = np.array(img)

    # Normalize
    img_array = img_array / 255.0

    # CNN shape
    img_array = img_array.reshape(1, 28, 28, 1)

    return img_array


# ==============================
# PREDICT ROUTE
# ==============================
@app.route('/predict', methods=['POST'])
def predict():
    file = request.files['file']
    img_array = preprocess_image(file.read())

    prediction = model.predict(img_array)
    digit = int(np.argmax(prediction))
    confidence = float(np.max(prediction))

    return jsonify({
        'digit': digit,
        'confidence': round(confidence * 100, 2)
    })


# ==============================
# RUN
# ==============================
if __name__ == "__main__":
    app.run(debug=True)