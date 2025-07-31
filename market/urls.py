# trading_app_project_backend/market/urls.py
from django.urls import path
from .views import *

urlpatterns = [
    # Corrected path for FetchTickerDataByTimestampView
    # It now correctly expects a 'ticker' in the URL path
    path('data/<str:ticker>/', FetchTickerDataByTimestampView.as_view(), name='fetch_ticker_data_by_timestamp'),
    path('fetchTickers/', FetchAllTickersCurrentDataView.as_view(), name='fetch_tickers_list'),
    path('historical/daily/<str:ticker>/', FetchHistoricalDailyDataView.as_view(), name='fetch_historical_daily_data'),

]