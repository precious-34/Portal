"""
trading_school/urls.py  –  Root URL configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('portal.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


# ────────────────────────────────────────────────────────────────────────────
"""
portal/urls.py  –  App-level URL patterns
"""
# Save this block into portal/urls.py separately (split shown below)

