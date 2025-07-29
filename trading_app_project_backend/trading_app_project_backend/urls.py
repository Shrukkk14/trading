# trading_app_project_backend/trading_app_project/urls.py

from django.contrib import admin
from django.urls import path, include # Make sure 'include' is imported

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Include the market app's URLs
    # Any URL starting with 'market/' will be handled by the market app's urls.py
    path('market/', include('market.urls')), 

    # You would also include other apps here as you build them, e.g.:
    # path('auth/', include('users.urls')),
    # path('portfolio/', include('portfolio.urls')),
    # path('orders/', include('orders.urls')),
    # path('reports/', include('reports.urls')),
    # path('news/', include('news.urls')),
]