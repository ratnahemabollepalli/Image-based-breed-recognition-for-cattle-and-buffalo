from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from recognition.models import BreedScan
from django.db.models import Count
from django.db.models.functions import TruncMonth
import json

@login_required
def report_dashboard(request):
    # Summary Metrics
    total_scans = BreedScan.objects.filter(user=request.user).count()
    breeds_count = BreedScan.objects.filter(user=request.user).values('breed_name').distinct().count()
    
    # Breed Distribution (for Pie Chart)
    breed_data = BreedScan.objects.filter(user=request.user).values('breed_name').annotate(count=Count('id'))
    breed_labels = [item['breed_name'] for item in breed_data]
    breed_values = [item['count'] for item in breed_data]

    # Monthly Trends (for Bar Chart)
    monthly_data = BreedScan.objects.filter(user=request.user).annotate(month=TruncMonth('scanned_at')).values('month').annotate(count=Count('id')).order_by('month')
    month_labels = [item['month'].strftime("%b") for item in monthly_data]
    month_values = [item['count'] for item in monthly_data]

    context = {
        'total_scans': total_scans,
        'breeds_count': breeds_count,
        'breed_labels': json.dumps(breed_labels),
        'breed_values': json.dumps(breed_values),
        'month_labels': json.dumps(month_labels),
        'month_values': json.dumps(month_values),
    }
    return render(request, 'reports/report_dashboard.html', context)