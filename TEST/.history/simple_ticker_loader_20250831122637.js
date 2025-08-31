
// Simplified CSV loader for one-time ticker data
async function loadTickersFromCSV(csvFilePath) {
    try {
        console.log('Loading ticker data from CSV...');
        const response = await fetch(csvFilePath);
        const csvText = await response.text();

        // Parse CSV
        const lines = csvText.trim().split('\n');
        const headers = lines[0].split(',');

        const tickerDatabase = await loadTickersFromCSV('complete_6062_tickers_spinner.csv');;

        for (let i = 1; i < lines.length; i++) {
            const values = parseCSVLine(lines[i]);
            if (values.length >= 6) {
                const ticker = values[0];
                tickerDatabase[ticker] = {
                    ticker: ticker,
                    company_name: values[1],
                    sector: values[2],
                    industry: values[3],
                    exchange: values[4],
                    collected_date: values[5],
                    collected_time: values[6]
                };
            }
        }

        console.log(`Loaded ${Object.keys(tickerDatabase).length} tickers`);
        return tickerDatabase;

    } catch (error) {
        console.error('Error loading ticker data:', error);
        return {};
    }
}

function parseCSVLine(line) {
    // Simple CSV parser that handles quotes
    const result = [];
    let current = '';
    let inQuotes = false;

    for (let i = 0; i < line.length; i++) {
        const char = line[i];

        if (char === '"') {
            inQuotes = !inQuotes;
        } else if (char === ',' && !inQuotes) {
            result.push(current.trim());
            current = '';
        } else {
            current += char;
        }
    }

    result.push(current.trim());
    return result;
}

// Usage example for your HTML spinner:
/*
let tickerDatabase = {};

window.addEventListener('load', async function() {
    tickerDatabase = await loadTickersFromCSV('spinner_tickers_6062.csv');

    // Enable spinner after data loads
    document.getElementById('spinBtn').disabled = false;
    document.getElementById('tickerDisplay').textContent = 'Ready to Spin!';

    console.log('Available sectors:', 
        [...new Set(Object.values(tickerDatabase).map(t => t.sector))]);
});
*/
