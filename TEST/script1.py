# Create Python code to download all stock ticker data and save as CSV for the HTML spinner
ticker_downloader_code = '''
import yfinance as yf
import pandas as pd
import requests
import time
from datetime import datetime
import csv

class StockTickerDownloader:
    """
    Download comprehensive stock ticker data and save as CSV for HTML spinner
    """
    
    def __init__(self):
        self.all_tickers = []
        self.stock_data = []
    
    def get_nasdaq_tickers(self):
        """
        Get NASDAQ ticker list from official NASDAQ source
        """
        try:
            print("📥 Downloading NASDAQ ticker list...")
            url = "https://www.nasdaqtrader.com/dynamic/symdir/nasdaqlisted.txt"
            response = requests.get(url)
            
            if response.status_code == 200:
                lines = response.text.strip().split('\\n')
                tickers = []
                
                # Skip header and footer
                for line in lines[1:-1]:  # Skip first and last line
                    parts = line.split('|')
                    if len(parts) >= 2:
                        ticker = parts[0].strip()
                        company_name = parts[1].strip()
                        
                        # Filter out test issues and invalid tickers
                        if ticker and not ticker.startswith('#') and len(ticker) <= 5:
                            tickers.append({
                                'ticker': ticker,
                                'name': company_name,
                                'exchange': 'NASDAQ'
                            })
                
                print(f"✅ Found {len(tickers)} NASDAQ tickers")
                return tickers
            else:
                print("❌ Failed to download NASDAQ tickers")
                return []
                
        except Exception as e:
            print(f"❌ Error downloading NASDAQ tickers: {e}")
            return []
    
    def get_nyse_tickers(self):
        """
        Get NYSE ticker list from official source
        """
        try:
            print("📥 Downloading NYSE ticker list...")
            url = "https://www.nasdaqtrader.com/dynamic/symdir/otherlisted.txt"
            response = requests.get(url)
            
            if response.status_code == 200:
                lines = response.text.strip().split('\\n')
                tickers = []
                
                # Skip header and footer
                for line in lines[1:-1]:
                    parts = line.split('|')
                    if len(parts) >= 2:
                        ticker = parts[0].strip()
                        company_name = parts[1].strip()
                        exchange = parts[2].strip() if len(parts) > 2 else 'NYSE'
                        
                        # Filter valid tickers
                        if ticker and not ticker.startswith('#') and len(ticker) <= 5:
                            tickers.append({
                                'ticker': ticker,
                                'name': company_name,
                                'exchange': exchange
                            })
                
                print(f"✅ Found {len(tickers)} NYSE/Other tickers")
                return tickers
            else:
                print("❌ Failed to download NYSE tickers")
                return []
                
        except Exception as e:
            print(f"❌ Error downloading NYSE tickers: {e}")
            return []
    
    def get_stock_details_batch(self, tickers, batch_size=50):
        """
        Get detailed stock information in batches
        """
        print(f"📊 Getting stock details for {len(tickers)} tickers...")
        all_stock_data = []
        
        # Process in batches to avoid overwhelming the API
        for i in range(0, len(tickers), batch_size):
            batch = tickers[i:i + batch_size]
            batch_tickers = [stock['ticker'] for stock in batch]
            
            print(f"Processing batch {i//batch_size + 1}/{(len(tickers)-1)//batch_size + 1} ({len(batch_tickers)} tickers)")
            
            try:
                # Create ticker objects
                for stock_info in batch:
                    ticker = stock_info['ticker']
                    
                    try:
                        # Get stock info
                        yf_ticker = yf.Ticker(ticker)
                        info = yf_ticker.info
                        
                        # Get recent price data
                        hist = yf_ticker.history(period="5d")
                        
                        current_price = None
                        price_change = None
                        percent_change = None
                        
                        if not hist.empty:
                            current_price = round(hist['Close'].iloc[-1], 2)
                            if len(hist) > 1:
                                prev_price = hist['Close'].iloc[-2]
                                price_change = round(current_price - prev_price, 2)
                                percent_change = round((price_change / prev_price) * 100, 2)
                        
                        # Determine sector categories
                        sector = info.get('sector', 'Unknown')
                        if sector == 'Unknown' or sector is None:
                            # Try to categorize based on industry or name
                            industry = info.get('industry', '').lower()
                            name = stock_info['name'].lower()
                            
                            if any(word in industry or word in name for word in ['tech', 'software', 'internet', 'computer']):
                                sector = 'Technology'
                            elif any(word in industry or word in name for word in ['bank', 'financial', 'insurance']):
                                sector = 'Financial Services'
                            elif any(word in industry or word in name for word in ['health', 'pharma', 'medical', 'drug']):
                                sector = 'Healthcare'
                            elif any(word in industry or word in name for word in ['retail', 'consumer', 'food', 'beverage']):
                                sector = 'Consumer'
                            elif any(word in industry or word in name for word in ['energy', 'oil', 'gas', 'utility']):
                                sector = 'Energy'
                            else:
                                sector = 'Other'
                        
                        stock_data = {
                            'ticker': ticker,
                            'company_name': info.get('longName', stock_info['name']),
                            'sector': sector,
                            'industry': info.get('industry', 'N/A'),
                            'current_price': current_price,
                            'price_change': price_change,
                            'percent_change': percent_change,
                            'market_cap': info.get('marketCap'),
                            'founded': None,  # Not available in yfinance
                            'exchange': stock_info['exchange'],
                            'currency': info.get('currency', 'USD'),
                            'country': info.get('country', 'US'),
                            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        }
                        
                        all_stock_data.append(stock_data)
                        
                    except Exception as e:
                        # Add basic info even if detailed data fails
                        all_stock_data.append({
                            'ticker': ticker,
                            'company_name': stock_info['name'],
                            'sector': 'Unknown',
                            'industry': 'N/A',
                            'current_price': None,
                            'price_change': None,
                            'percent_change': None,
                            'market_cap': None,
                            'founded': None,
                            'exchange': stock_info['exchange'],
                            'currency': 'USD',
                            'country': 'US',
                            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        })
                
                # Rate limiting - pause between batches
                time.sleep(1)
                
            except Exception as e:
                print(f"❌ Error processing batch: {e}")
                continue
        
        print(f"✅ Processed {len(all_stock_data)} stocks successfully")
        return all_stock_data
    
    def save_to_csv(self, stock_data, filename="all_us_stocks_data.csv"):
        """
        Save stock data to CSV file for HTML spinner
        """
        try:
            print(f"💾 Saving {len(stock_data)} stocks to {filename}...")
            
            # Define CSV columns
            fieldnames = [
                'ticker', 'company_name', 'sector', 'industry', 
                'current_price', 'price_change', 'percent_change',
                'market_cap', 'founded', 'exchange', 'currency', 
                'country', 'last_updated'
            ]
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for stock in stock_data:
                    writer.writerow(stock)
            
            print(f"✅ Successfully saved to {filename}")
            return filename
            
        except Exception as e:
            print(f"❌ Error saving to CSV: {e}")
            return None
    
    def download_all_stock_data(self, output_file="all_us_stocks_spinner_data.csv"):
        """
        Download all US stock ticker data and save for HTML spinner
        """
        print("🚀 Starting comprehensive US stock data download...")
        print("This may take several minutes due to API rate limits.")
        
        # Step 1: Get ticker lists
        nasdaq_tickers = self.get_nasdaq_tickers()
        nyse_tickers = self.get_nyse_tickers()
        
        # Combine all tickers
        all_tickers = nasdaq_tickers + nyse_tickers
        print(f"📊 Total tickers to process: {len(all_tickers)}")
        
        if not all_tickers:
            print("❌ No tickers found. Exiting.")
            return None
        
        # Step 2: Get detailed stock information
        stock_data = self.get_stock_details_batch(all_tickers, batch_size=25)
        
        # Step 3: Save to CSV
        csv_file = self.save_to_csv(stock_data, output_file)
        
        if csv_file:
            print(f"\\n🎉 Download completed!")
            print(f"📁 File: {csv_file}")
            print(f"📊 Total stocks: {len(stock_data)}")
            
            # Show sector breakdown
            sectors = {}
            for stock in stock_data:
                sector = stock['sector']
                sectors[sector] = sectors.get(sector, 0) + 1
            
            print("\\n📈 Sector breakdown:")
            for sector, count in sorted(sectors.items(), key=lambda x: x[1], reverse=True):
                print(f"   {sector}: {count} stocks")
        
        return csv_file
    
    def create_sample_data(self, output_file="sample_stocks_spinner_data.csv"):
        """
        Create sample stock data for testing (faster than full download)
        """
        print("📊 Creating sample stock data for testing...")
        
        # Sample of popular stocks across sectors
        sample_tickers = [
            # Technology
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX', 'CRM', 'ORCL',
            # Financial
            'JPM', 'BAC', 'WFC', 'C', 'GS', 'V', 'MA', 'AXP', 'COF', 'USB',
            # Healthcare  
            'JNJ', 'PFE', 'UNH', 'CVS', 'ABBV', 'MRK', 'TMO', 'ABT', 'DHR', 'BMY',
            # Consumer
            'WMT', 'HD', 'PG', 'KO', 'PEP', 'MCD', 'NKE', 'SBUX', 'TGT', 'COST',
            # Industrial
            'BA', 'CAT', 'GE', 'MMM', 'HON', 'UPS', 'FDX', 'LMT', 'RTX', 'DE',
            # Energy
            'XOM', 'CVX', 'COP', 'EOG', 'SLB', 'MPC', 'PSX', 'VLO', 'OXY', 'KMI',
            # Communication
            'DIS', 'CMCSA', 'VZ', 'T', 'CHTR', 'TMUS', 'FOXA', 'PARA', 'WBD', 'NWSA'
        ]
        
        sample_stock_info = []
        for ticker in sample_tickers:
            sample_stock_info.append({
                'ticker': ticker,
                'name': f'{ticker} Inc.',  # Placeholder name
                'exchange': 'NASDAQ' if ticker in ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX'] else 'NYSE'
            })
        
        # Get detailed data
        stock_data = self.get_stock_details_batch(sample_stock_info, batch_size=10)
        
        # Save to CSV
        csv_file = self.save_to_csv(stock_data, output_file)
        return csv_file


def main():
    """
    Main function to run the stock data downloader
    """
    downloader = StockTickerDownloader()
    
    print("=== US Stock Data Downloader for HTML Spinner ===\\n")
    print("Choose an option:")
    print("1. Download ALL US stocks (~6000+ tickers) - Takes 30+ minutes")
    print("2. Create sample dataset (~70 popular stocks) - Takes 2-3 minutes")
    
    choice = input("\\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        print("\\n⚠️  Full download selected. This will take 30+ minutes...")
        print("The process includes rate limiting to respect API limits.")
        proceed = input("Continue? (y/n): ").strip().lower()
        
        if proceed == 'y':
            csv_file = downloader.download_all_stock_data()
        else:
            print("Download cancelled.")
            return
            
    elif choice == "2":
        print("\\n📊 Creating sample dataset...")
        csv_file = downloader.create_sample_data()
    else:
        print("Invalid choice. Creating sample dataset...")
        csv_file = downloader.create_sample_data()
    
    if csv_file:
        print(f"\\n✅ CSV file ready for HTML spinner: {csv_file}")
        print("\\n📋 To use with your HTML spinner:")
        print("1. Upload the CSV file to your web server")
        print("2. Update the JavaScript in your HTML to load from this CSV")
        print("3. The CSV contains all necessary data: ticker, company name, sector, prices, etc.")


if __name__ == "__main__":
    main()
'''

# Save the ticker downloader code
with open('stock_ticker_downloader.py', 'w', encoding='utf-8') as f:
    f.write(ticker_downloader_code)

print("Stock ticker downloader created: stock_ticker_downloader.py")

# Create JavaScript code to load CSV data in HTML spinner
js_csv_loader = '''
// JavaScript code to load CSV data for HTML spinner
// Add this to your HTML spinner to load stock data from CSV file

async function loadStockDataFromCSV(csvFilePath) {
    try {
        const response = await fetch(csvFilePath);
        const csvText = await response.text();
        
        // Parse CSV data
        const lines = csvText.trim().split('\\n');
        const headers = lines[0].split(',');
        
        const stockData = {};
        
        for (let i = 1; i < lines.length; i++) {
            const values = lines[i].split(',');
            const ticker = values[0];
            
            stockData[ticker] = {
                ticker: values[0],
                company_name: values[1],
                sector: values[2],
                industry: values[3],
                current_price: parseFloat(values[4]) || null,
                price_change: parseFloat(values[5]) || null,
                percent_change: parseFloat(values[6]) || null,
                market_cap: parseInt(values[7]) || null,
                founded: values[8] || null,
                exchange: values[9],
                currency: values[10],
                country: values[11],
                last_updated: values[12],
                company_age: null // Calculate if needed
            };
        }
        
        return stockData;
        
    } catch (error) {
        console.error('Error loading CSV data:', error);
        return {};
    }
}

// Usage in your HTML spinner:
/*
<script>
let stockDatabase = {};

// Load data when page loads
window.addEventListener('load', async function() {
    stockDatabase = await loadStockDataFromCSV('all_us_stocks_spinner_data.csv');
    console.log(`Loaded ${Object.keys(stockDatabase).length} stocks`);
    
    // Update your spinner to use this data
    const allTickers = Object.keys(stockDatabase);
    console.log('Sample tickers:', allTickers.slice(0, 10));
});
</script>
*/
'''

with open('csv_loader_for_spinner.js', 'w', encoding='utf-8') as f:
    f.write(js_csv_loader)

print("JavaScript CSV loader created: csv_loader_for_spinner.js")

print("\\n🎯 COMPLETE SOLUTION CREATED:")
print("\\n📁 Files generated:")
print("1. stock_ticker_downloader.py - Downloads all US stock data")
print("2. csv_loader_for_spinner.js - Loads CSV data in HTML")
print("\\n🚀 How to use:")
print("1. Run: python stock_ticker_downloader.py")
print("2. Choose option 2 for quick sample (70 stocks) or option 1 for all stocks (6000+)")
print("3. Use the generated CSV file with your HTML spinner")
print("4. The CSV includes all data: prices, sectors, company info, etc.")

# Show sample of what the CSV will look like
print("\\n📊 CSV Structure:")
print("ticker,company_name,sector,industry,current_price,price_change,percent_change,market_cap,founded,exchange,currency,country,last_updated")
print("AAPL,Apple Inc.,Technology,Consumer Electronics,189.50,2.45,1.31,3400000000000,,NASDAQ,USD,US,2025-08-29 23:26:00")
print("MSFT,Microsoft Corporation,Technology,Software,428.75,-3.22,-0.74,3200000000000,,NASDAQ,USD,US,2025-08-29 23:26:00")