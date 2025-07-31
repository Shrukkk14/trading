# trading_app_project_backend/market/views.py
import os
import csv
from datetime import datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from django.conf import settings

# Keep other imports and views as they were, or add them here if this is a fresh file

class FetchTickerDataByTimestampView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, ticker):
        """
        Fetches specific minute-by-minute stock data for a given ticker and timestamp
        from local CSV files located in market/livedata/.

        Expected URL: /market/data/<ticker>/?timestamp=YYYY-MM-DD HH:MM:SS
        Example: /market/data/AAPL/?timestamp=2025-06-30%2009:30:00
        """
        requested_timestamp_str = request.query_params.get('timestamp')
        
        if not requested_timestamp_str:
            return Response(
                {"error": "Timestamp parameter is required. Format: YYYY-MM-DD HH:MM:SS"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # --- MODIFICATION START ---
        # Construct the file path for CSV in the new 'livedata' directory
        live_data_dir = os.path.join(settings.BASE_DIR, 'market', 'livedata')
        # Use ticker.lower() to match the filename convention 'simulated_{tickername}_live.csv'
        file_path = os.path.join(live_data_dir, f"simulated_{ticker.lower()}_live.csv") 
        # --- MODIFICATION END ---

        if not os.path.exists(file_path):
            return Response(
                {"error": f"Data file for ticker '{ticker}' not found at {file_path}. Please check the ticker name and file existence."},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            found_data = None
            with open(file_path, 'r', newline='') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    if row.get('timestamp') == requested_timestamp_str:
                        found_data = row
                        break

            if found_data:
                try:
                    # Convert numeric fields from string to float/int
                    found_data['ticker'] = ticker
                    found_data['open'] = float(found_data['open'])
                    found_data['high'] = float(found_data['high'])
                    found_data['low'] = float(found_data['low'])
                    found_data['close'] = float(found_data['close'])
                    found_data['volume'] = int(found_data['volume'])
                except ValueError as ve:
                    return Response(
                        {"error": f"Data conversion error in CSV for {ticker}: {str(ve)}. Check numeric formats."},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )
                return Response(found_data, status=status.HTTP_200_OK)
            else:
                return Response(
                    {"message": f"No data found for {ticker} at timestamp {requested_timestamp_str} in {file_path}"},
                    status=status.HTTP_404_NOT_FOUND
                )

        except Exception as e:
            return Response(
                {"error": f"An unexpected error occurred while reading CSV for {ticker}: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            

# Helper function to parse CSV timestamps consistently
def parse_csv_timestamp(timestamp_str):
    """Parses a timestamp string from CSV into a datetime object."""
    return datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")

# --- Corrected API VIEW: FetchAllTickersCurrentDataView (acting as a Market Snapshot) ---
class FetchAllTickersCurrentDataView(APIView):
    permission_classes = [AllowAny]

    # Define the specific list of tickers to display
    TARGET_TICKERS = ["AAPL", "GOOG", "MSFT", "TSLA", "UL", "WMT", "IBM"]
    
    def get(self, request):
        """
        Returns a market snapshot for all TARGET_TICKERS at a specific minute.
        The minute is provided via the 'timestamp' query parameter.

        Expected URL: /market/fetchTickers/?timestamp=YYYY-MM-DD HH:MM:SS
        Example: /market/fetchTickers/?timestamp=2025-06-30%2009:30:00
        Also works with: /market/fetchTickers/?timestamp=2025-06-30%2009:30
        """
        requested_timestamp_str = request.query_params.get('timestamp')
        
        if not requested_timestamp_str:
            return Response(
                {"error": "Timestamp parameter is required. Format: YYYY-MM-DD HH:MM:SS or YYYY-MM-DD HH:MM."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Try parsing with seconds first
            requested_dt = datetime.strptime(requested_timestamp_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            try:
                # If that fails, try parsing without seconds (assume :00)
                requested_dt = datetime.strptime(requested_timestamp_str, "%Y-%m-%d %H:%M")
                requested_dt = requested_dt.replace(second=0) # Ensure seconds are 0 for consistent comparison
            except ValueError:
                return Response(
                    {"error": "Invalid timestamp format. Use YYYY-MM-DD HH:MM:SS or YYYY-MM-DD HH:MM."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        live_data_dir = os.path.join(settings.BASE_DIR, 'market', 'livedata')
        market_snapshot_data = []
        
        for ticker in self.TARGET_TICKERS:
            file_path = os.path.join(live_data_dir, f"simulated_{ticker.lower()}_live.csv")

            if not os.path.exists(file_path):
                print(f"Warning: Data file for {ticker} not found at {file_path}. Skipping this ticker.")
                continue

            try:
                found_data_for_minute = None
                with open(file_path, 'r', newline='') as csvfile:
                    reader = csv.DictReader(csvfile)
                    for row in reader:
                        try:
                            row_dt = parse_csv_timestamp(row.get('timestamp'))
                        except ValueError:
                            # Log a warning but continue processing other rows/tickers
                            print(f"Warning: Invalid timestamp format in {ticker} CSV row: {row.get('timestamp')}. Skipping row.")
                            continue
                        
                        # Compare only up to the minute for an exact match
                        if row_dt == requested_dt:
                            found_data_for_minute = row
                            break # Found the exact minute's entry, stop reading this CSV

                if found_data_for_minute:
                    try:
                        # Convert numeric fields from string to float/int
                        open_price = float(found_data_for_minute['open'])
                        close_price = float(found_data_for_minute['close'])
                        high_price = float(found_data_for_minute['high'])
                        low_price = float(found_data_for_minute['low'])
                        volume = int(found_data_for_minute['volume'])
                        
                        # Calculate change for this specific minute (close - open of that minute)
                        change = close_price - open_price 

                        market_snapshot_data.append({
                            'ticker': ticker,
                            'LTP': close_price, # Last Traded Price for this minute is its close
                            'high': high_price, # High for this minute
                            'low': low_price,   # Low for this minute
                            'open': open_price, # Open for this minute
                            'change': change,   # Change within this minute
                            'volume': volume,   # Volume for this minute
                            'timestamp': found_data_for_minute['timestamp'] # The exact timestamp found
                        })
                    except ValueError as ve:
                        print(f"Warning: Data conversion error for {ticker} at {requested_timestamp_str}: {str(ve)}. Skipping ticker for this timestamp.")
                else:
                    # If data for this specific minute is not found for a ticker,
                    # you might include it with nulls or a message, or simply skip it.
                    # For now, we'll just print a warning and not include it in the response.
                    print(f"Warning: No data found for {ticker} at timestamp {requested_timestamp_str} in {file_path}.")

            except Exception as e:
                print(f"Error processing CSV for {ticker} at {requested_timestamp_str}: {e}. Skipping this ticker.")
                continue
        
        # Sort the final list by ticker name for consistent display
        market_snapshot_data.sort(key=lambda x: x['ticker'])

        if not market_snapshot_data:
            return Response({"message": "No data found for any target ticker at the specified timestamp."}, status=status.HTTP_404_NOT_FOUND)

        return Response(market_snapshot_data, status=status.HTTP_200_OK)
    
    
    

# --- NEW API VIEW: FetchHistoricalDailyDataView ---
class FetchHistoricalDailyDataView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, ticker):
        """
        Fetches historical daily stock data for a given ticker from its CSV file.
        
        Expected URL: /market/historical/daily/<ticker>/
        Example: /market/historical/daily/GOOG/
        """
        # Construct the file path for daily historical CSV
        # Assuming daily historical data is in 'market/historicaldata/'
        historical_data_dir = os.path.join(settings.BASE_DIR, 'market', 'historicaldata')
        # Assuming filenames like 'GOOG_daily_data.csv'
        file_path = os.path.join(historical_data_dir, f"{ticker.upper()}_2025_historical.csv") 

        if not os.path.exists(file_path):
            return Response(
                {"error": f"Historical daily data file for ticker '{ticker}' not found at {file_path}. Please check the ticker name and file existence."},
                status=status.HTTP_404_NOT_FOUND
            )

        historical_data = []
        try:
            with open(file_path, 'r', newline='') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    try:
                        # Convert numeric fields from string to float/int
                        row['open'] = float(row['open'])
                        row['high'] = float(row['high'])
                        row['low'] = float(row['low'])
                        row['close'] = float(row['close'])
                        row['adjusted_close'] = float(row['adjusted_close'])
                        row['volume'] = int(row['volume'])
                        row['dividend_amount'] = float(row['dividend_amount'])
                        row['split_coefficient'] = float(row['split_coefficient'])
                        
                        # Append the processed row
                        historical_data.append(row)
                    except ValueError as ve:
                        print(f"Warning: Data conversion error in CSV for {ticker} at {row.get('timestamp')}: {str(ve)}. Skipping row.")
                        continue # Skip this row if conversion fails

            if historical_data:
                # Optionally, sort by timestamp if not guaranteed by CSV order
                # historical_data.sort(key=lambda x: datetime.strptime(x['timestamp'], "%Y-%m-%d"))
                return Response(historical_data, status=status.HTTP_200_OK)
            else:
                return Response(
                    {"message": f"No historical daily data found for {ticker} in {file_path}"},
                    status=status.HTTP_404_NOT_FOUND
                )

        except Exception as e:
            return Response(
                {"error": f"An unexpected error occurred while reading historical CSV for {ticker}: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )  