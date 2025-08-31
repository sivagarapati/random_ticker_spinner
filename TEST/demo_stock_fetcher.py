
# Quick Demo Script for Stock Data Fetcher
# Run this after installing: pip install yfinance pandas requests

from stock_data_fetcher import StockDataFetcher
import json

def quick_demo():
    """Quick demonstration of key features"""

    print("🚀 Stock Data Fetcher Quick Demo\n")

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

    print("\n" + "="*50)

    # Get multiple tech stocks
    print("\n📊 Getting multiple tech stocks...")
    tech_stocks = ['AAPL', 'MSFT', 'GOOGL', 'TSLA']
    multi_data = fetcher.get_multiple_stocks_yfinance(tech_stocks)

    print("Tech Stock Prices:")
    for ticker, data in multi_data.items():
        if "error" not in data:
            change_emoji = "📈" if data['percent_change'] > 0 else "📉"
            print(f"{change_emoji} {ticker}: ${data['current_price']} ({data['percent_change']:+.2f}%)")
        else:
            print(f"❌ {ticker}: Error fetching data")

    print("\n" + "="*50)

    # Save Apple data to CSV
    print("\n💾 Saving Apple data to CSV...")
    if "error" not in aapl:
        csv_file = fetcher.save_to_csv(aapl, "demo_apple_data.csv")
        if csv_file:
            print(f"✅ Saved to {csv_file}")

    print("\n🎉 Demo completed! Check the generated CSV file.")

if __name__ == "__main__":
    quick_demo()
