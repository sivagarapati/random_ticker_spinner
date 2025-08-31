# Create a simple demonstration script showing the code in action
demo_script = '''
# Quick Demo Script for Stock Data Fetcher
# Run this after installing: pip install yfinance pandas requests

from stock_data_fetcher import StockDataFetcher
import json

def quick_demo():
    """Quick demonstration of key features"""
    
    print("🚀 Stock Data Fetcher Quick Demo\\n")
    
    # Initialize the fetcher
    fetcher = StockDataFetcher()
    
    # Get Apple stock data
    print("📈 Getting Apple (AAPL) data...")
    aapl = fetcher.get_stock_data_yfinance("AAPL")
    
    if "error" not in aapl:
        print(f"✅ {aapl['company_name']}")
        print(f"💰 Price: ${aapl['current_price']}")
        print(f"📊 Change: {aapl['price_change']:+.2f} ({aapl['percent_change']:+.2f}%)")
        print(f"🏢 Sector: {aapl['sector']}")
        print(f"📈 Market Cap: ${aapl['market_cap']:,}" if aapl['market_cap'] != 'N/A' else "📈 Market Cap: N/A")
    else:
        print(f"❌ Error: {aapl['error']}")
    
    print("\\n" + "="*50)
    
    # Get multiple tech stocks
    print("\\n📊 Getting multiple tech stocks...")
    tech_stocks = ['AAPL', 'MSFT', 'GOOGL', 'TSLA']
    multi_data = fetcher.get_multiple_stocks_yfinance(tech_stocks)
    
    print("Tech Stock Prices:")
    for ticker, data in multi_data.items():
        if "error" not in data:
            change_emoji = "📈" if data['percent_change'] > 0 else "📉"
            print(f"{change_emoji} {ticker}: ${data['current_price']} ({data['percent_change']:+.2f}%)")
        else:
            print(f"❌ {ticker}: Error fetching data")
    
    print("\\n" + "="*50)
    
    # Save Apple data to CSV
    print("\\n💾 Saving Apple data to CSV...")
    if "error" not in aapl:
        csv_file = fetcher.save_to_csv(aapl, "demo_apple_data.csv")
        if csv_file:
            print(f"✅ Saved to {csv_file}")
    
    print("\\n🎉 Demo completed! Check the generated CSV file.")

if __name__ == "__main__":
    quick_demo()
'''

# Save demo script
with open('demo_stock_fetcher.py', 'w', encoding='utf-8') as f:
    f.write(demo_script)

print("Demo script created: demo_stock_fetcher.py")

# Create requirements file
requirements = '''yfinance>=0.2.18
pandas>=1.5.0
requests>=2.28.0
'''

with open('requirements.txt', 'w', encoding='utf-8') as f:
    f.write(requirements)

print("Requirements file created: requirements.txt")

# Create a simple usage example
usage_example = '''
# ===============================
# STOCK DATA FETCHER USAGE EXAMPLES
# ===============================

from stock_data_fetcher import StockDataFetcher

# 1. Initialize fetcher
fetcher = StockDataFetcher()

# 2. Get single stock data
apple_data = fetcher.get_stock_data_yfinance("AAPL")
print(f"Apple price: ${apple_data['current_price']}")

# 3. Get multiple stocks
tech_stocks = fetcher.get_multiple_stocks_yfinance(['AAPL', 'MSFT', 'GOOGL'])

# 4. Get trending stocks
trending = fetcher.get_trending_stocks(limit=5)

# 5. Save data to CSV
fetcher.save_to_csv(apple_data, "apple_data.csv")

# 6. Monitor price (advanced)
# monitor_stock_price("TSLA", 250.0, check_interval=30)

# 7. With Alpha Vantage API (optional)
# fetcher_av = StockDataFetcher(alpha_vantage_key="YOUR_API_KEY")
# data_av = fetcher_av.get_stock_data_alpha_vantage("AAPL")
'''

print("\\nUsage examples:")
print(usage_example)