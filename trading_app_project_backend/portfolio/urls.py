# trading_app_project_backend/portfolio/urls.py
from django.urls import path
from .views import PortfolioView

urlpatterns = [
    path('', PortfolioView.as_view(), name='user_portfolio'), # e.g., /api/portfolio/
]