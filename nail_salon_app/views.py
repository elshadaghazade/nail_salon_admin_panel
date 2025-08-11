# nail_salon_app/views.py
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404
from .models import NailSalon
from typing import Any

@login_required
def nailsalon_report(_: Any, pk: int) -> HttpResponse:
    obj = get_object_or_404(NailSalon, pk=pk)
    html = obj.lh_report_html
    if not html:
        raise Http404("No Lighthouse report saved for this item.")

    resp = HttpResponse(html, content_type="text/html; charset=utf-8")
    # Tighten things up a bit:
    resp["X-Content-Type-Options"] = "nosniff"
    resp["X-Frame-Options"] = "SAMEORIGIN"  # can be viewed inside admin if needed
    resp["Referrer-Policy"] = "same-origin"
    # Lighthouse report is self-contained and uses inline CSS/JS. Allow inline.
    resp["Content-Security-Policy"] = "default-src 'self' 'unsafe-inline' data: blob:;"
    return resp