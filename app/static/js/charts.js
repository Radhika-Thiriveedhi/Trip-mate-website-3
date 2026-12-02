// Chart.js renderers with Warm Terracotta & Deep Sage palette (No generic cold blue)
function initAnalyticsChart(canvasId, monthlyData) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || !monthlyData || monthlyData.length === 0) return;

  const labels = monthlyData.map(d => d.month);
  const revenues = monthlyData.map(d => d.revenue);
  const bookings = monthlyData.map(d => d.bookings);

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Revenue (₹)',
          data: revenues,
          backgroundColor: '#D95D39', // Warm Terracotta
          borderRadius: 6,
          yAxisID: 'y'
        },
        {
          label: 'Bookings Count',
          data: bookings,
          type: 'line',
          borderColor: '#2A9D8F', // Deep Sage
          backgroundColor: '#2A9D8F',
          borderWidth: 3,
          tension: 0.35,
          yAxisID: 'y1'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
          labels: {
            font: { family: 'Plus Jakarta Sans', weight: '600' }
          }
        }
      },
      scales: {
        y: {
          type: 'linear',
          display: true,
          position: 'left',
          grid: { color: '#F1ECE4' },
          ticks: {
            callback: value => '₹' + (value / 1000) + 'k'
          }
        },
        y1: {
          type: 'linear',
          display: true,
          position: 'right',
          grid: { drawOnChartArea: false }
        },
        x: {
          grid: { display: false }
        }
      }
    }
  });
}

function initCategoryExpensePie(canvasId, categoryData) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || !categoryData || categoryData.length === 0) return;

  const labels = categoryData.map(c => c.category);
  const data = categoryData.map(c => c.amount);

  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: [
          '#D95D39', // Terracotta
          '#2A9D8F', // Sage
          '#E5A823', // Amber
          '#E76F51', // Burnt Orange
          '#264653', // Deep Slate Forest
          '#94A3B8'  // Stone Muted
        ],
        borderWidth: 2,
        borderColor: '#FFFFFF'
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { font: { family: 'Plus Jakarta Sans' } }
        }
      },
      cutout: '65%'
    }
  });
}
