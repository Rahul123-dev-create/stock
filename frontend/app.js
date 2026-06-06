// Global Configuration
const API_BASE_URL = 'http://127.0.0.1:8000';
let currentChart = null;

// Initialize Dashboard components on page render
document.addEventListener('DOMContentLoaded', () => {
    initializeDashboard();
});

/**
 * Orchestrates dashboard bootsrapping steps
 */
async function initializeDashboard() {
    try {
        const companies = await fetchCompanies();
        renderCompanySidebar(companies);
        
        // Auto-select the first available company to provide a clean initial state
        if (companies && companies.length > 0) {
            selectCompany(companies[0]);
        }
    } catch (error) {
        console.error('Failed to initialize dashboard matrix:', error);
    }
}

/**
 * Fetches the master list of unique stock symbols from FastAPI
 */
async function fetchCompanies() {
    const response = await fetch(`${API_BASE_URL}/companies`);
    if (!response.ok) throw new Error('Network error pulling tickers');
    return await response.json();
}

/**
 * Appends interactive ticker elements to the sidebar panel
 */
function renderCompanySidebar(companies) {
    const listContainer = document.getElementById('company-list');
    listContainer.innerHTML = ''; // Evict initial loading placeholder

    companies.forEach(symbol => {
        const li = document.createElement('li');
        li.textContent = symbol;
        li.setAttribute('data-symbol', symbol);
        li.addEventListener('click', () => selectCompany(symbol));
        listContainer.appendChild(li);
    });
}

/**
 * Coordinates layout mutations when a user clicks a company item
 */
async function selectCompany(symbol) {
    // Synchronize UI highlight states across sidebar elements
    document.querySelectorAll('#company-list li').forEach(li => {
        li.classList.remove('active');
        if (li.getAttribute('data-symbol') === symbol) {
            li.classList.add('active');
        }
    });

    document.getElementById('chart-title').textContent = `${symbol} Historical Price Matrix`;

    try {
        // Run network lookups concurrently to optimize load speeds
        const [historicalData, technicalSummary] = await Promise.all([
            fetchHistoricalData(symbol),
            fetchTickerSummary(symbol)
        ]);

        updateMetricsScoreboard(technicalSummary);
        renderPriceChart(historicalData, symbol);
    } catch (error) {
        console.error(`Error loading data profiles for ${symbol}:`, error);
    }
}

async function fetchHistoricalData(symbol) {
    const response = await fetch(`${API_BASE_URL}/data/${symbol}`);
    if (!response.ok) throw new Error(`Failed to load historical timeline for ${symbol}`);
    return await response.json();
}

async function fetchTickerSummary(symbol) {
    const response = await fetch(`${API_BASE_URL}/summary/${symbol}`);
    if (!response.ok) throw new Error(`Failed to load technical statistics profile for ${symbol}`);
    return await response.json();
}

/**
 * Binds active payload parameters to the DOM scoreboard positions
 */
function updateMetricsScoreboard(summary) {
    document.getElementById('metric-close').textContent = `₹${summary.latest_close.toFixed(2)}`;
    document.getElementById('metric-high').textContent = `₹${summary.high_52w.toFixed(2)}`;
    document.getElementById('metric-low').textContent = `₹${summary.low_52w.toFixed(2)}`;
    
    // Bind our custom analytical calculation metric
    const volatilityPct = (summary.volatility_score * 100).toFixed(2);
    document.getElementById('metric-volatility').textContent = `${volatilityPct}%`;
}

/**
 * Instantiates or re-draws the active Chart.js canvas object
 */
function renderPriceChart(historicalRecords, symbol) {
    const ctx = document.getElementById('stockChart').getContext('2d');

    // Isolate properties into simple primitive tracking arrays
    const chartLabels = historicalRecords.map(record => record.date);
    const closingPrices = historicalRecords.map(record => record.close);
    const movingAverages = historicalRecords.map(record => record.ma_7);

    // Completely destroy the previous layout instance if it exists to avoid rendering memory conflicts
    if (currentChart) {
        currentChart.destroy();
    }

    // Build line chart schema definition
    currentChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: chartLabels,
            datasets: [
                {
                    label: 'Closing Market Price',
                    data: closingPrices,
                    borderColor: '#38bdf8', // Theme cyan
                    backgroundColor: 'rgba(56, 189, 248, 0.05)',
                    borderWidth: 2,
                    pointRadius: 2,
                    fill: true,
                    tension: 0.1
                },
                {
                    label: '7-Day Simple Moving Average',
                    data: movingAverages,
                    borderColor: '#f59e0b', // Accent amber
                    borderWidth: 1.5,
                    borderDash: [5, 5], // Dotted tracking layout
                    pointRadius: 0,
                    fill: false,
                    tension: 0.2
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: '#94a3b8' } // Synchronize text styling to CSS layout theme
                }
            },
            scales: {
                x: {
                    grid: { color: '#334155' },
                    ticks: { color: '#94a3b8', maxTicksLimit: 10 }
                },
                y: {
                    grid: { color: '#334155' },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });
}