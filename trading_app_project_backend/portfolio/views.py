# trading_app_project_backend/portfolio/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import PortfolioHolding # Import the PortfolioHolding model

class PortfolioView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        # Fetch all portfolio holdings for the authenticated user
        # Use select_related to efficiently fetch related Stock data in one query
        holdings = PortfolioHolding.objects.filter(user=user).select_related('stock').order_by('stock__ticker')
        
        portfolio_data = []
        for holding in holdings:
            # In a real app, you'd fetch live LTP here.
            # For this demo, let's assume a dummy LTP or fetch it from a simple source.
            # You could integrate with your simulated market data API here if needed.
            # Example: from market.views import FetchAllTickersCurrentDataView (requires internal call logic)
            
            # For now, we'll use a placeholder for current LTP.
            # In a real scenario, you'd make an API call or have a background service
            # update this from real-time market data.
            current_ltp = holding.average_cost # Placeholder: using average cost as dummy LTP
            # To make it more dynamic, you'd need to fetch the latest price from your CSVs
            # For example, you could call your FetchAllTickersCurrentDataView internally
            # Or, if you have a separate "live price" mechanism, use that.

            current_value = holding.shares_owned * current_ltp
            unrealized_profit_loss = current_value - holding.total_invested

            portfolio_data.append({
                'ticker': holding.stock.ticker,
                'companyName': holding.stock.company_name,
                'sharesOwned': holding.shares_owned,
                'averageCost': float(holding.average_cost), # Ensure float for JSON
                'totalInvested': float(holding.total_invested), # Ensure float for JSON
                'currentLTP': float(current_ltp), # Ensure float for JSON
                'currentValue': float(current_value), # Ensure float for JSON
                'unrealizedProfitLoss': float(unrealized_profit_loss), # Ensure float for JSON
                'lastUpdated': holding.last_updated.isoformat() if holding.last_updated else None
            })
        
        return Response(portfolio_data, status=status.HTTP_200_OK)