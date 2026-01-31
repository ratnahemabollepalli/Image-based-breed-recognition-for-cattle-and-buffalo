from django.shortcuts import render, get_object_or_404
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

@login_required
def history_detail(request, scan_id):
    scan = get_object_or_404(
        BreedScan,
        id=scan_id,
        user=request.user
    )
    return render(request, 'history/history_detail.html', {
        'scan': scan
    })