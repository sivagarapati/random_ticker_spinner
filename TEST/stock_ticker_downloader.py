# Create comprehensive Python code to get latest stock ticker data
# Using multiple methods: yfinance (most popular), Alpha Vantage, and direct API calls

code_content = '''
import yfinance as yf
import pandas as pd
import requests
import json
from datetime import datetime, timedelta
import time

class StockDataFetcher:
    """
    Comprehensive stock data fetcher using multiple APIs
    Supports yfinance, Alpha Vantage, and other free APIs
    """
    
    def __init__(self, alpha_vantage_key=None):
        """
        Initialize the stock data fetcher
        
        Args:
            alpha_vantage_key (str): Optional Alpha Vantage API key for enhanced data
        """
        self.alpha_vantage_key = alpha_vantage_key
        self.alpha_vantage_base = 'https://www.alphavantage.co/query'
    
    def get_stock_data_yfinance(self, ticker, period="1d", interval="1m"):
        """
        Get latest stock data using yfinance (most reliable free option)
        
        Args:
            ticker (str): Stock ticker symbol (e.g., 'AAPL')
            period (str): Time period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
            interval (str): Data interval ('1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h', '1d', '5d', '1wk', '1mo', '3mo')
        
        Returns:
            dict: Stock data including current price, change, and historical data
        """
        try:
            # Create ticker object
            stock = yf.Ticker(ticker)
            
            # Get current info
            info = stock.info
            
            # Get historical data
            hist = stock.history(period=period, interval=interval)
            
            if hist.empty:
                return {"error": f"No data found for ticker {ticker}"}
            
            # Get latest price data
            latest = hist.iloc[-1]
            previous = hist.iloc[-2] if len(hist) > 1 else latest
            
            # Calculate changes
            current_price = latest['Close']
            previous_close = previous['Close']
            price_change = current_price - previous_close
            percent_change = (price_change / previous_close) * 100
            
            return {
                "ticker": ticker,
                "company_name": info.get('longName', 'N/A'),
                "sector": info.get('sector', 'N/A'),
                "industry": info.get('industry', 'N/A'),
                "current_price": round(current_price, 2),
                "price_change": round(price_change, 2),
                "percent_change": round(percent_change, 2),
                "volume": int(latest['Volume']),
                "market_cap": info.get('marketCap', 'N/A'),
                "pe_ratio": info.get('trailingPE', 'N/A'),
                "52_week_high": info.get('fiftyTwoWeekHigh', 'N/A'),
                "52_week_low": info.get('fiftyTwoWeekLow', 'N/A'),
                "dividend_yield": info.get('dividendYield', 'N/A'),
                "exchange": info.get('exchange', 'N/A'),
                "currency": info.get('currency', 'USD'),
                "last_updated": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "historical_data": hist.tail(10).to_dict('records')  # Last 10 data points
            }
            
        except Exception as e:
            return {"error": f"Error fetching data for {ticker}: {str(e)}"}
    
    def get_multiple_stocks_yfinance(self, tickers, period="1d"):
        """
        Get data for multiple stocks at once using yfinance
        
        Args:
            tickers (list): List of ticker symbols
            period (str): Time period for historical data
        
        Returns:
            dict: Dictionary with ticker as key and stock data as value
        """
        results = {}
        
        try:
            # Download data for all tickers at once (more efficient)
            data = yf.download(tickers, period=period, group_by='ticker', progress=False)
            
            for ticker in tickers:
                try:
                    # Get individual stock info
                    stock = yf.Ticker(ticker)
                    info = stock.info
                    
                    # Extract data for this ticker
                    if len(tickers) == 1:
                        ticker_data = data
                    else:
                        ticker_data = data[ticker]
                    
                    if ticker_data.empty:
                        results[ticker] = {"error": f"No data found for {ticker}"}
                        continue
                    
                    # Get latest and previous close
                    latest = ticker_data.iloc[-1]
                    previous = ticker_data.iloc[-2] if len(ticker_data) > 1 else latest
                    
                    current_price = latest['Close']
                    previous_close = previous['Close']
                    price_change = current_price - previous_close
                    percent_change = (price_change / previous_close) * 100
                    
                    results[ticker] = {
                        "ticker": ticker,
                        "company_name": info.get('longName', 'N/A'),
                        "current_price": round(current_price, 2),
                        "price_change": round(price_change, 2),
                        "percent_change": round(percent_change, 2),
                        "volume": int(latest['Volume']),
                        "market_cap": info.get('marketCap', 'N/A'),
                        "sector": info.get('sector', 'N/A'),
                        "last_updated": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    
                except Exception as e:
                    results[ticker] = {"error": f"Error processing {ticker}: {str(e)}"}
            
            return results
            
        except Exception as e:
            return {"error": f"Error fetching multiple stocks: {str(e)}"}
    
    def get_stock_data_alpha_vantage(self, ticker, function="GLOBAL_QUOTE"):
        """
        Get stock data using Alpha Vantage API (requires API key)
        
        Args:
            ticker (str): Stock ticker symbol
            function (str): Alpha Vantage function type
        
        Returns:
            dict: Stock data from Alpha Vantage
        """
        if not self.alpha_vantage_key:
            return {"error": "Alpha Vantage API key required"}
        
        try:
            params = {
                'function': function,
                'symbol': ticker,
                'apikey': self.alpha_vantage_key
            }
            
            response = requests.get(self.alpha_vantage_base, params=params)
            data = response.json()
            
            if "Global Quote" in data:
                quote = data["Global Quote"]
                return {
                    "ticker": ticker,
                    "current_price": float(quote.get("05. price", 0)),
                    "price_change": float(quote.get("09. change", 0)),
                    "percent_change": float(quote.get("10. change percent", "0%").replace("%", "")),
                    "volume": int(quote.get("06. volume", 0)),
                    "high": float(quote.get("03. high", 0)),
                    "low": float(quote.get("04. low", 0)),
                    "open": float(quote.get("02. open", 0)),
                    "previous_close": float(quote.get("08. previous close", 0)),
                    "last_updated": quote.get("07. latest trading day", "")
                }
            else:
                return {"error": f"Invalid response from Alpha Vantage: {data}"}
                
        except Exception as e:
            return {"error": f"Error fetching data from Alpha Vantage: {str(e)}"}
    
    def get_trending_stocks(self, limit=10):
        """
        Get trending stocks using yfinance
        
        Args:
            limit (int): Number of trending stocks to return
        
        Returns:
            list: List of trending stock data
        """
        try:
            # Popular stock tickers to check
            popular_tickers = [
                'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX',
                'JPM', 'V', 'JNJ', 'WMT', 'PG', 'UNH', 'HD', 'DIS', 'BAC', 'CRM'
            ]
            
            trending = []
            for ticker in popular_tickers[:limit]:
                data = self.get_stock_data_yfinance(ticker, period="1d")
                if "error" not in data:
                    trending.append({
                        "ticker": ticker,
                        "company": data["company_name"],
                        "price": data["current_price"],
                        "change": data["price_change"],
                        "change_percent": data["percent_change"]
                    })
            
            # Sort by absolute percentage change (most volatile)
            trending.sort(key=lambda x: abs(x["change_percent"]), reverse=True)
            return trending
            
        except Exception as e:
            return {"error": f"Error fetching trending stocks: {str(e)}"}
    
    def save_to_csv(self, data, filename=None):
        """
        Save stock data to CSV file
        
        Args:
            data (dict or list): Stock data to save
            filename (str): Output filename (optional)
        
        Returns:
            str: Filename of saved CSV
        """
        if not filename:
            filename = f"stock_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            if isinstance(data, dict):
                if "error" in data:
                    print(f"Cannot save data with error: {data['error']}")
                    return None
                
                # Single stock data
                df = pd.DataFrame([data])
            elif isinstance(data, list):
                # Multiple stocks or trending data
                df = pd.DataFrame(data)
            else:
                print("Invalid data format for CSV export")
                return None
            
            df.to_csv(filename, index=False)
            print(f"Data saved to {filename}")
            return filename
            
        except Exception as e:
            print(f"Error saving to CSV: {str(e)}")
            return None


# Example usage and demonstration
def main():
    """
    Demonstration of the StockDataFetcher class
    """
    print("=== Stock Data Fetcher Demo ===\\n")
    
    # Initialize fetcher
    fetcher = StockDataFetcher()
    
    # Example 1: Get single stock data
    print("1. Getting Apple (AAPL) stock data:")
    aapl_data = fetcher.get_stock_data_yfinance("AAPL")
    if "error" not in aapl_data:
        print(f"   Company: {aapl_data['company_name']}")
        print(f"   Current Price: ${aapl_data['current_price']}")
        print(f"   Change: ${aapl_data['price_change']} ({aapl_data['percent_change']:.2f}%)")
        print(f"   Volume: {aapl_data['volume']:,}")
        print(f"   Market Cap: ${aapl_data['market_cap']:,}" if aapl_data['market_cap'] != 'N/A' else "   Market Cap: N/A")
    else:
        print(f"   Error: {aapl_data['error']}")
    
    print("\\n" + "="*50 + "\\n")
    
    # Example 2: Get multiple stocks
    print("2. Getting multiple tech stocks:")
    tech_stocks = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'META']
    multi_data = fetcher.get_multiple_stocks_yfinance(tech_stocks)
    
    for ticker, data in multi_data.items():
        if "error" not in data:
            print(f"   {ticker}: ${data['current_price']} ({data['percent_change']:+.2f}%)")
        else:
            print(f"   {ticker}: {data['error']}")
    
    print("\\n" + "="*50 + "\\n")
    
    # Example 3: Get trending stocks
    print("3. Top trending stocks:")
    trending = fetcher.get_trending_stocks(limit=5)
    if isinstance(trending, list):
        for i, stock in enumerate(trending, 1):
            print(f"   {i}. {stock['ticker']} ({stock['company'][:30]}...): ")
            print(f"      ${stock['price']} ({stock['change_percent']:+.2f}%)")
    else:
        print(f"   Error: {trending.get('error', 'Unknown error')}")
    
    print("\\n" + "="*50 + "\\n")
    
    # Example 4: Save data to CSV
    print("4. Saving Apple data to CSV:")
    if "error" not in aapl_data:
        csv_file = fetcher.save_to_csv(aapl_data, "apple_stock_data.csv")
        if csv_file:
            print(f"   ✓ Data saved to {csv_file}")
    
    print("\\nDemo completed!")


if __name__ == "__main__":
    main()


# Additional utility functions for advanced usage
def get_sector_stocks(sector_tickers, fetcher):
    """
    Get stock data for a specific sector
    
    Args:
        sector_tickers (list): List of tickers in the sector
        fetcher (StockDataFetcher): Fetcher instance
    
    Returns:
        dict: Sector stock data
    """
    return fetcher.get_multiple_stocks_yfinance(sector_tickers)


def monitor_stock_price(ticker, target_price, check_interval=60):
    """
    Monitor a stock price and alert when it reaches target
    
    Args:
        ticker (str): Stock ticker to monitor
        target_price (float): Target price to alert on
        check_interval (int): Check interval in seconds
    """
    fetcher = StockDataFetcher()
    print(f"Monitoring {ticker} for target price of ${target_price}")
    
    while True:
        try:
            data = fetcher.get_stock_data_yfinance(ticker, period="1d", interval="1m")
            if "error" not in data:
                current_price = data["current_price"]
                print(f"{datetime.now().strftime('%H:%M:%S')} - {ticker}: ${current_price}")
                
                if current_price >= target_price:
                    print(f"🚨 ALERT: {ticker} reached target price of ${target_price}!")
                    break
            else:
                print(f"Error: {data['error']}")
            
            time.sleep(check_interval)
            
        except KeyboardInterrupt:
            print("\\nMonitoring stopped by user")
            break
        except Exception as e:
            print(f"Error in monitoring: {str(e)}")
            time.sleep(check_interval)


# Installation and setup instructions
"""
INSTALLATION INSTRUCTIONS:

1. Install required packages:
   pip install yfinance pandas requests

2. Optional - For Alpha Vantage API:
   - Sign up at https://www.alphavantage.co/support/#api-key
   - Get free API key (500 requests/day)
   - Initialize with: fetcher = StockDataFetcher(alpha_vantage_key="YOUR_KEY")

3. Usage examples:
   - Single stock: fetcher.get_stock_data_yfinance("AAPL")
   - Multiple stocks: fetcher.get_multiple_stocks_yfinance(["AAPL", "MSFT"])
   - Trending stocks: fetcher.get_trending_stocks()
   - Save to CSV: fetcher.save_to_csv(data, "filename.csv")

4. Advanced features:
   - Price monitoring: monitor_stock_price("AAPL", 200.0)
   - Sector analysis: get_sector_stocks(tech_tickers, fetcher)
   - Historical data: Available in the returned data structure

5. Free alternatives if yfinance fails:
   - Alpha Vantage (free tier: 5 calls/minute, 500 calls/day)
   - Finnhub (free tier: 60 calls/minute)
   - Polygon.io (free tier: 5 calls/minute)
"""
'''

# Save the Python code to a file
with open('stock_data_fetcher.py', 'w', encoding='utf-8') as f:
    f.write(code_content)

print("Comprehensive Python stock data fetcher created!")
print("\\n📁 File: stock_data_fetcher.py")
print("\\n🚀 FEATURES:")
print("✅ Latest stock prices with yfinance")
print("✅ Multiple API support (yfinance, Alpha Vantage)")  
print("✅ Batch processing for multiple stocks")
print("✅ Real-time price monitoring")
print("✅ CSV export functionality")
print("✅ Error handling and fallbacks")
print("✅ Trending stocks detection")
print("✅ Comprehensive stock information")
print("\\n📊 DATA INCLUDED:")
print("• Current price & daily changes")
print("• Volume, market cap, P/E ratio") 
print("• 52-week high/low")
print("• Company info (name, sector, industry)")
print("• Historical data points")
print("• Dividend yield")
print("\\n🔧 INSTALLATION:")
print("pip install yfinance pandas requests")