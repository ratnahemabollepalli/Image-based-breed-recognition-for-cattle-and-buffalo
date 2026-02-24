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
    return render(request, 'landing.html')

# ============================================================
# USER PORTAL
# ============================================================

@login_required
def user_dashboard(request):
    user_scans = BreedScan.objects.filter(user=request.user)

    context = {
        'total_scans': user_scans.count(),
        'this_week': user_scans.filter(
            scanned_at__gte=timezone.now() - timedelta(days=7)
        ).count(),
        'breeds_found': user_scans.values('breed_name').distinct().count(),
        'avg_accuracy': '94.5%',
        'recent_scans': user_scans.order_by('-scanned_at')[:5],
        'unread_notifications': Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count(),
    }

    return render(request, 'portal/user_dashboard.html', context)

# ============================================================
# AI RECOGNITION
# ============================================================

@login_required
def ai_lens_view(request):
    return render(request, 'recognition/upload.html')


@login_required
def api_recognize_breed(request):
    if request.method == 'POST' and request.FILES.get('image'):
        try:
            image_file = request.FILES['image']
            image_content = PIL.Image.open(image_file)

            prompt = (
                "Identify the Indian cattle or buffalo breed in this image. "
                "Return ONLY JSON like: "
                "{\"breed\": \"name\", \"type\": \"type\", \"confidence\": 90}"
            )

            response = client.models.generate_content(
                model="gemini-1.5-flash",
                contents=[prompt, image_content]
            )

            ai_data = json.loads(response.text.strip())

            scan_record = BreedScan.objects.create(
                user=request.user,
                image=image_file,
                breed_name=ai_data.get('breed'),
                cattle_type=ai_data.get('type'),
                confidence_score=ai_data.get('confidence'),
                is_validated=False  # dataset review flag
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
# ADMIN PANEL
# ============================================================

@user_passes_test(lambda u: u.is_superuser)
def admin_dashboard_view(request):
    return render(request, 'dashboards/admin_dashboard.html', {
        'total_users': get_user_model().objects.count(),
        'total_scans_global': BreedScan.objects.count(),
        'total_breeds_db': Breed.objects.count(),
        'system_status': 'Operational',
        'model_version': 'v2.1.4',
        'breeds_list': Breed.objects.all()[:10],
        'recent_global_scans': BreedScan.objects.all().order_by('-scanned_at')[:8]
    })


@user_passes_test(lambda u: u.is_superuser)
def admin_analytics_view(request):
    """
    Combines System Inference Logs and Dataset Review logic.
    """
    # 1. Statistics for the Header Cards
    breed_counts = BreedScan.objects.values('breed_name').annotate(total=Count('id')).order_by('-total')
    
    # 2. Logic for the Dataset Review (Pending Validation)
    recent_uploads = BreedScan.objects.filter(
        is_validated=False
    ).order_by('-scanned_at')[:12]

    context = {
        'labels': [b['breed_name'] for b in breed_counts],
        'data': [b['total'] for b in breed_counts],
        'recent_uploads': recent_uploads,
        'total_training_images': BreedScan.objects.count(),
        'validated_count': BreedScan.objects.filter(is_validated=True).count(),
        'pending_count': BreedScan.objects.filter(is_validated=False).count(),
        'header_title': "Intelligence Analytics & Logs"
    }

    return render(request, 'portal/admin_dataset.html', context)

@user_passes_test(lambda u: u.is_superuser)
def toggle_user_status(request, user_id):
    user = get_object_or_404(get_user_model(), id=user_id)
    if not user.is_superuser:
        user.is_active = not user.is_active
        user.save()
        messages.info(request, f"Status updated for {user.email}")
    return redirect('admin_user_directory')


# ============================================================
# DATASET VALIDATION
# ============================================================

@user_passes_test(lambda u: u.is_superuser)
def dataset_validate(request, scan_id):
    scan = get_object_or_404(BreedScan, id=scan_id)
    scan.is_validated = True
    scan.save()
    messages.success(request, "Image validated.")
    return redirect('portal:admin_analytics')


@user_passes_test(lambda u: u.is_superuser)
def dataset_discard(request, scan_id):
    scan = get_object_or_404(BreedScan, id=scan_id)
    scan.delete()
    messages.warning(request, "Image discarded.")
    return redirect('portal:admin_analytics')


@user_passes_test(lambda u: u.is_superuser)
def explorer_directory_view(request):
    """
    Final optimized view for the Explorer (User) Directory.
    Calculates activity stats and lists all system nodes (users).
    """
    User = get_user_model()
    
    # Fetch all users and count their individual BreedScans
    explorers = User.objects.annotate(
        scan_count=Count('breedscan')
    ).order_by('-date_joined')

    context = {
        'explorers': explorers,
        'total_explorers': explorers.count(),
        # Count users who logged in within the last 24 hours
        'active_nodes': explorers.filter(
            last_login__gte=timezone.now() - timedelta(days=1)
        ).count(),
        'header_title': "Explorer Directory",
        'system_status': 'Operational',
        'model_version': 'v3.2.1-Quantum'
    }
    
    return render(request, 'portal/explorer_directory.html', context)

# Add this under the "USER PORTAL" section
@login_required
def breed_library_view(request):
    # Fetch all breeds to display in the library
    breeds = Breed.objects.all()
    return render(request, 'portal/breed_library.html', {'breeds': breeds})