from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from recognition.models import BreedScan

@login_required
def history_list(request):
    # Fetch scans for the current user, newest first
    scans = BreedScan.objects.filter(user=request.user).order_by('-scanned_at')
    
    context = {
        'scans': scans,
        'scan_count': scans.count(),
    }
    return render(request, 'history/history_list.html', context)