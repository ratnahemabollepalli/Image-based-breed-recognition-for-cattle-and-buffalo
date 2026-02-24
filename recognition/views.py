import json
import re
import logging
import PIL.Image

from google import genai
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings

from .models import BreedScan
from notifications.models import Notification
from .ml_engine import predict_with_local_model

logger = logging.getLogger(__name__)

client = genai.Client(api_key=settings.AI_API_KEY)


# =========================================================
# Helper: Extract JSON safely from Gemini response
# =========================================================
def extract_json(text: str):
    """
    Extract first JSON object from model output.
    Handles markdown fences and extra text safely.
    """
    if not text:
        return None

    try:
        cleaned = text.strip()

        # remove markdown fences if present
        cleaned = cleaned.replace("```json", "").replace("```", "")

        match = re.search(r"\{[\s\S]*?\}", cleaned)
        if not match:
            logger.warning("No JSON found in Gemini response")
            return None

        data = json.loads(match.group())

        if not isinstance(data, dict):
            return None

        return data

    except Exception as e:
        logger.exception(f"JSON extraction failed: {e}")
        return None


# =========================================================
# Helper: Normalize confidence to 0–100 int
# =========================================================
def normalize_confidence(value):
    try:
        if isinstance(value, str):
            value = value.replace("%", "").strip()

        value = float(value)

        # handle 0–1 scale
        if value <= 1:
            value *= 100

        value = int(round(value))
        return max(0, min(100, value))

    except Exception:
        return 0


# =========================================================
# Main View
# =========================================================
@login_required
def upload_image(request):
    if request.method == "POST" and request.FILES.get("cattle_image"):
        image_file = request.FILES["cattle_image"]

        # ---------------- IMAGE LOAD ----------------
        try:
            img = PIL.Image.open(image_file).convert("RGB")
        except Exception as e:
            logger.exception(f"Image open failed: {e}")
            return render(
                request,
                "recognition/upload.html",
                {"error": "Invalid image file."},
            )

        # rewind so Django can save it later
        image_file.seek(0)

        ai_data = None

        # ================= GEMINI FIRST =================
        try:
            prompt = """
You are an expert in Indian livestock breeds.

Identify the cattle or buffalo breed in this image.

If the breed is not Indian, still return the correct breed name.

Return ONLY valid JSON:
{
  "breed": "Breed Name",
  "type": "Cattle or Buffalo",
  "confidence": number between 0 and 100
}

Rules:
- confidence must be numeric
- no explanations
- no markdown
"""

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt, img],
            )

            raw_text = getattr(response, "text", None)
            logger.info(f"Gemini raw response: {raw_text}")

            ai_data = extract_json(raw_text)

        except Exception as e:
            logger.exception(f"Gemini call failed: {e}")
            ai_data = None

        # ================= FALLBACK =================
        if not ai_data:
            logger.warning("Using local model fallback")
            try:
                ai_data = predict_with_local_model(img)
            except Exception:
                logger.exception("Local model failed")
                ai_data = {
                    "breed": "Unknown",
                    "type": "Cattle",
                    "confidence": 0,
                }

        # ================= SANITIZE =================
        breed = ai_data.get("breed") or "Unknown"
        cattle_type = ai_data.get("type") or "Cattle"
        confidence = normalize_confidence(ai_data.get("confidence", 0))

        # ================= SAVE =================
        prediction = BreedScan.objects.create(
            user=request.user,
            image=image_file,
            breed_name=breed,
            cattle_type=cattle_type,
            confidence_score=confidence,
        )

        # FIX STARTS HERE: Add the dynamic property for the SVG circle animation
        # 364.4 is the circumference of your SVG circle. 
        # We calculate how much of the "stroke" to hide based on confidence.
        prediction.confidence_score_negative = - (364.4 * (confidence / 100))
        # FIX ENDS HERE

        Notification.objects.create(
            user=request.user,
            title="Recognition Complete",
            message=f"{prediction.breed_name} detected with {prediction.confidence_score}%",
            notification_type="success",
        )

        return render(
            request,
            "recognition/result.html",
            {"result": prediction},
        )

    return render(request, "recognition/upload.html")
