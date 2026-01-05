// Chart.js configuration and functions

// Default chart options
const defaultChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            position: 'bottom',
            labels: {
                padding: 20,
                usePointStyle: true
            }
        }
    }
};

// Color schemes
const colorSchemes = {
    primary: [
        '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF',
        '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF6384'
    ],
    blue: '#36A2EB',
    success: '#198754',
    warning: '#ffc107',
    danger: '#dc3545',
    info: '#0dcaf0'
};

// Load customer hours chart for dashboard
async function loadCustomerHoursChart() {
    try {
        const response = await fetch('/api/chart-data?type=customer_hours');
        const data = await response.json();
        
        if (data.error) {
            console.error('Chart data error:', data.error);
            return;
        }
        
        const ctx = document.getElementById('customerHoursChart');
        if (!ctx) return;
        
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.labels,
                datasets: [{
                    data: data.data,
                    backgroundColor: data.backgroundColor || colorSchemes.primary,
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                ...defaultChartOptions,
                plugins: {
                    ...defaultChartOptions.plugins,
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const label = context.label || '';
                                const value = context.parsed;
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((value / total) * 100).toFixed(1);
                                return `${label}: ${value}h (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });
        
    } catch (error) {
        console.error('Error loading customer hours chart:', error);
    }
}

// Load monthly trend chart for dashboard
async function loadMonthlyTrendChart() {
    try {
        const response = await fetch('/api/chart-data?type=monthly_trend');
        const data = await response.json();
        
        if (data.error) {
            console.error('Chart data error:', data.error);
            return;
        }
        
        const ctx = document.getElementById('monthlyTrendChart');
        if (!ctx) return;
        
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Hours',
                    data: data.data,
                    borderColor: colorSchemes.blue,
                    backgroundColor: colorSchemes.blue + '20',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 3,
                    pointBackgroundColor: colorSchemes.blue,
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 5
                }]
            },
            options: {
                ...defaultChartOptions,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Hours'
                        },
                        grid: {
                            color: 'rgba(255, 255, 255, 0.1)'
                        }
                    },
                    x: {
                        grid: {
                            color: 'rgba(255, 255, 255, 0.1)'
                        }
                    }
                },
                plugins: {
                    ...defaultChartOptions.plugins,
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `Hours: ${context.parsed.y}h`;
                            }
                        }
                    }
                }
            }
        });
        
    } catch (error) {
        console.error('Error loading monthly trend chart:', error);
    }
}

// Load customer hours chart for reports page
async function loadReportsCustomerChart() {
    try {
        const response = await fetch('/api/chart-data?type=customer_hours');
        const data = await response.json();
        
        if (data.error) {
            console.error('Chart data error:', data.error);
            return;
        }
        
        const ctx = document.getElementById('reportsCustomerChart');
        if (!ctx) return;
        
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Hours',
                    data: data.data,
                    backgroundColor: colorSchemes.primary,
                    borderColor: colorSchemes.primary,
                    borderWidth: 1,
                    borderRadius: 4
                }]
            },
            options: {
                ...defaultChartOptions,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Hours'
                        },
                        grid: {
                            color: 'rgba(255, 255, 255, 0.1)'
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                },
                plugins: {
                    ...defaultChartOptions.plugins,
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `Hours: ${context.parsed.y}h`;
                            }
                        }
                    }
                }
            }
        });
        
    } catch (error) {
        console.error('Error loading reports customer chart:', error);
    }
}

// Load monthly trend chart for reports page
async function loadReportsMonthlyChart() {
    try {
        const response = await fetch('/api/chart-data?type=monthly_trend');
        const data = await response.json();
        
        if (data.error) {
            console.error('Chart data error:', data.error);
            return;
        }
        
        const ctx = document.getElementById('reportsMonthlyChart');
        if (!ctx) return;
        
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Hours',
                    data: data.data,
                    backgroundColor: colorSchemes.info,
                    borderColor: colorSchemes.info,
                    borderWidth: 1,
                    borderRadius: 4
                }]
            },
            options: {
                ...defaultChartOptions,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Hours'
                        },
                        grid: {
                            color: 'rgba(255, 255, 255, 0.1)'
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                },
                plugins: {
                    ...defaultChartOptions.plugins,
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `Hours: ${context.parsed.y}h`;
                            }
                        }
                    }
                }
            }
        });
        
    } catch (error) {
        console.error('Error loading reports monthly chart:', error);
    }
}

// Utility function to create a simple chart
function createSimpleChart(canvasId, type, data, options = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    const mergedOptions = {
        ...defaultChartOptions,
        ...options
    };
    
    return new Chart(ctx, {
        type: type,
        data: data,
        options: mergedOptions
    });
}

// Export functions for use in templates
window.chartFunctions = {
    loadCustomerHoursChart,
    loadMonthlyTrendChart,
    loadReportsCustomerChart,
    loadReportsMonthlyChart,
    createSimpleChart
};
