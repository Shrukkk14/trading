# trading_app_project_backend/portfolio/models.py
from django.db import models
from django.conf import settings # To get AUTH_USER_MODEL

class PortfolioHolding(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='portfolio_holdings')
    stock = stock = models.CharField(max_length=10,  null=False, blank=False)
    shares_owned = models.PositiveIntegerField(default=0, null=False, blank=False)
    average_cost = models.DecimalField(max_digits=18, decimal_places=4, default=0.0000, null=False, blank=False)
    total_invested = models.DecimalField(max_digits=18, decimal_places=4, default=0.0000, null=False, blank=False)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Portfolio Holding"
        verbose_name_plural = "Portfolio Holdings"
        unique_together = ('user', 'stock') # Ensure a user has only one entry per stock

    def __str__(self):
        return f"{self.user.name}'s {self.shares_owned} shares of {self.stock}"