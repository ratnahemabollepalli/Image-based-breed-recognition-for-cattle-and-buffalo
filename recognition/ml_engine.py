import numpy as np
import tensorflow as tf
import os
from django.conf import settings
from PIL import Image
import threading

MODEL_PATH = os.path.join(settings.BASE_DIR, "ml_models", "cattle_model.h5")

CLASS_NAMES = [
    "Gir",
    "Sahiwal",
    "Red Sindhi",
    "Murrah Buffalo",
    "Jersey",
    "Holstein Friesian"
]

# Thread-safe lazy loader
_model = None
_model_lock = threading.Lock()


def load_model_safe():
    global _model

    if _model is None:
        with _model_lock:
            if _model is None:
                print("Loading cattle model...")

                # Safe load with compile=False avoids many keras version issues
                _model = tf.keras.models.load_model(
                    MODEL_PATH,
                    compile=False
                )

                print("Model loaded successfully.")

    return _model


def preprocess_image(image: Image.Image):
    image = image.convert("RGB")
    image = image.resize((224, 224))
    arr = np.array(image).astype("float32") / 255.0
    arr = np.expand_dims(arr, axis=0)
    return arr


def predict_with_local_model(image: Image.Image):
    model = load_model_safe()

    img = preprocess_image(image)

    predictions = model.predict(img, verbose=0)[0]

    idx = int(np.argmax(predictions))
    confidence = float(predictions[idx] * 100)

    breed = CLASS_NAMES[idx]
    cattle_type = "Buffalo" if "Buffalo" in breed else "Cattle"

    return {
        "breed": breed,
        "type": cattle_type,
        "confidence": round(confidence, 2)
    }
