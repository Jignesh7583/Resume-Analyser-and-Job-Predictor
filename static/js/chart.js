document.addEventListener("DOMContentLoaded", function() {
  const ctx = document.getElementById('skillChart');
  
  if (!ctx) {
    console.error('Chart canvas not found');
    return;
  }
  
  const chartDataElement = document.getElementById('chartData');
  
  if (!chartDataElement) {
    console.error('Chart data not found');
    return;
  }
  
  const chartData = JSON.parse(chartDataElement.textContent);

  new Chart(ctx, {
    type: 'doughnut',
    data: chartData,
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { 
          position: 'bottom',
          labels: {
            padding: 15,
            font: {
              size: 13,
              weight: '500'
            },
            usePointStyle: true,
            pointStyle: 'circle'
          }
        },
        title: { 
          display: true, 
          text: 'Skill Match Overview',
          font: {
            size: 18,
            weight: 'bold'
          },
          padding: {
            top: 10,
            bottom: 20
          },
          color: '#333'
        },
        tooltip: {
          backgroundColor: 'rgba(0, 0, 0, 0.8)',
          padding: 12,
          titleFont: {
            size: 14,
            weight: 'bold'
          },
          bodyFont: {
            size: 13
          },
          cornerRadius: 8,
          displayColors: true,
          callbacks: {
            label: function(context) {
              let label = context.label || '';
              if (label) {
                label += ': ';
              }
              if (context.parsed !== null) {
                label += context.parsed + ' skills';
              }
              return label;
            }
          }
        }
      },
      layout: {
        padding: 20
      },
      cutout: '65%',
      animation: {
        animateRotate: true,
        animateScale: true,
        duration: 1500,
        easing: 'easeInOutQuart'
      }
    }
  });
});