from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import BreedScan
from notifications.models import Notification
from google import genai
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
    if request.method == 'POST' and request.FILES.get('image'):
        image_file = request.FILES['image']
        img = PIL.Image.open(image_file)
        image_file.seek(0)

        ai_data = None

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
                model="gemini-1.5-flash",
                contents=[prompt, img]
            )

            ai_data = extract_json(response.text)

        except Exception:
            ai_data = None

        if not ai_data:
            ai_data = {
                "breed": "Unknown",
                "type": "Cattle",
                "confidence": 0
            }

        scan = BreedScan.objects.create(
            user=request.user,
            image=image_file,
            breed_name=ai_data["breed"],
            cattle_type=ai_data["type"],
            confidence_score=ai_data["confidence"]
        )

        Notification.objects.create(
            user=request.user,
            title="Recognition Complete",
            message=f"{scan.breed_name} detected with {scan.confidence_score}%",
            notification_type="success"
        )

        return render(request, 'recognition/result.html', {
            'result': scan
        })

    return render(request, 'recognition/upload.html')
