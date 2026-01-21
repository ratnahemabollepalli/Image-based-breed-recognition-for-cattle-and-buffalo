import json
import base64
import PIL.Image
from google import genai
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.conf import settings
from django.http import JsonResponse
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

# Import your Phase 3 Models
from recognition.models import BreedScan
from breeds.models import Breed
from notifications.models import Notification

# ============================================================
# AI CONFIGURATION
# ============================================================
client = genai.Client(api_key=settings.AI_API_KEY)

# ============================================================
# PUBLIC VIEWS
# ============================================================

def landing_view(request):
    """The public landing page for the project."""
    return render(request, 'landing.html')

# ============================================================
# USER PORTAL (FARMER DASHBOARD)
# ============================================================

@login_required
def user_dashboard(request):
    """Main dashboard for authenticated Farmers/Users."""
    user_scans = BreedScan.objects.filter(user=request.user)

    context = {
        'total_scans': user_scans.count(),
        'this_week': user_scans.filter(
            scanned_at__gte=timezone.now() - timedelta(days=7)
        ).count(),
        'breeds_found': user_scans.values('breed_name').distinct().count(),
        'avg_accuracy': '94.5%',  # Placeholder
        'recent_scans': user_scans.order_by('-scanned_at')[:5],
        'unread_notifications': Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count(),
    }

    return render(request, 'portal/user_dashboard.html', context)

# ============================================================
# AI RECOGNITION (PHASE 3)
# ============================================================

@login_required
def ai_lens_view(request):
    """The UI for taking photos or uploading images."""
    return render(request, 'recognition/upload.html')

@login_required
def api_recognize_breed(request):
    """Backend API to handle Gemini AI Recognition."""
    if request.method == 'POST' and request.FILES.get('image'):
        try:
            image_file = request.FILES['image']
            image_content = PIL.Image.open(image_file)

            # AI Analysis Prompt for Livestock
            prompt = (
                "Identify the Indian cattle or buffalo breed in this image. "
                "Return ONLY the breed name, cattle type (Cattle/Buffalo), "
                "and confidence (0-100) in a JSON format: "
                "{\"breed\": \"name\", \"type\": \"type\", \"confidence\": 90}"
            )

            response = client.models.generate_content(
                model="gemini-1.5-flash",
                contents=[prompt, image_content]
            )

            # Parse JSON from AI response
            ai_data = json.loads(response.text.strip())

            # Save to Database
            scan_record = BreedScan.objects.create(
                user=request.user,
                image=image_file,
                breed_name=ai_data.get('breed'),
                cattle_type=ai_data.get('type'),
                confidence_score=ai_data.get('confidence')
            )

            return JsonResponse({
                'status': 'success',
                'breed': scan_record.breed_name,
                'confidence': scan_record.confidence_score,
                'scan_id': scan_record.id
            })

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request'}, status=400)

# ============================================================
# ADMINISTRATOR PANEL (PHASE 4)
# ============================================================

@user_passes_test(lambda u: u.is_superuser)
def admin_dashboard_view(request):
    """Main oversight dashboard for Administrators."""
    # Supporting your existing variables plus the new ones required by UI
    return render(request, 'dashboards/admin_dashboard.html', {
        'total_users': get_user_model().objects.count(),
        'total_scans_global': BreedScan.objects.count(),
        'total_breeds_db': Breed.objects.count(),
        'system_status': 'Operational',
        'model_version': 'v2.1.4',
        'breeds_list': Breed.objects.all()[:10], # List for the 'Breeds' tab
        'recent_global_scans': BreedScan.objects.all().order_by('-scanned_at')[:8]
    })

@user_passes_test(lambda u: u.is_superuser)
def admin_analytics_view(request):
    """Detailed charts and dataset hub metrics."""
    # Data for Chart.js
    breed_counts = BreedScan.objects.values('breed_name').annotate(total=Count('id'))
    
    return render(request, 'portal/admin_dataset.html', {
        'labels': [b['breed_name'] for b in breed_counts],
        'data': [b['total'] for b in breed_counts],
        'total_training_images': 4250, # Static placeholder for Phase 4 Dataset Hub
    })

@user_passes_test(lambda u: u.is_superuser)
def toggle_user_status(request, user_id):
    """Security management for users."""
    user = get_object_or_404(get_user_model(), id=user_id)
    if not user.is_superuser:
        user.is_active = not user.is_active
        user.save()
        messages.info(request, f"Status updated for {user.email}")
    return redirect('admin_user_directory')