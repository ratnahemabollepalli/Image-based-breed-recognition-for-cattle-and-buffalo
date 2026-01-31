from google import genai
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import BreedScan
from notifications.models import Notification
from .ml_engine import predict_with_local_model
import PIL.Image
import json
import re

client = genai.Client(api_key=settings.AI_API_KEY)


def extract_json(text):
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return json.loads(match.group())
    return None


@login_required
def upload_image(request):
    if request.method == 'POST' and request.FILES.get('cattle_image'):
        image_file = request.FILES['cattle_image']

        # Open image for AI
        img = PIL.Image.open(image_file)

        # rewind file pointer so Django can save it
        image_file.seek(0)

        ai_data = None

        # --- TRY GEMINI API FIRST ---
        try:
            prompt = """
            Identify the Indian cattle or buffalo breed in this image.

            Return JSON ONLY:
            {
                "breed": "Breed Name",
                "type": "Cattle or Buffalo",
                "confidence": 0-100
            }
            """

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt, img]
            )

            ai_data = extract_json(response.text)

        except Exception:
            ai_data = None

        # --- FALLBACK TO LOCAL .H5 MODEL ---
        if not ai_data:
            ai_data = predict_with_local_model(img)

        prediction = BreedScan.objects.create(
            user=request.user,
            image=image_file,
            breed_name=ai_data.get("breed", "Unknown"),
            cattle_type=ai_data.get("type", "Cattle"),
            confidence_score=ai_data.get("confidence", 0)
        )

        Notification.objects.create(
            user=request.user,
            title="Recognition Complete",
            message=f"{prediction.breed_name} detected with {prediction.confidence_score}%",
            notification_type="success"
        )

        return render(request, 'recognition/result.html', {'result': prediction})

    return render(request, 'recognition/upload.html')
