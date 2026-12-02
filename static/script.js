
// Live digital clock
function updateClock() {
    const now = new Date();

    document.getElementById("clock").textContent =
        now.toLocaleTimeString();
}

updateClock();
setInterval(updateClock, 1000);


// Parking analytics chart
const canvas = document.getElementById("parkingChart");

if (canvas && typeof Chart !== "undefined") {

    new Chart(canvas, {
        type: "line",

        data: {
            labels: chartHours.map(hour => hour + ":00"),

            datasets: [{
                label: "Vehicle Entries",
                data: chartCounts,

                borderColor: "#48aaff",
                backgroundColor: "rgba(72,170,255,0.15)",

                borderWidth: 3,
                fill: true,
                tension: 0.4,

                pointBackgroundColor: "#9d75ff",
                pointRadius: 5,
                pointHoverRadius: 8
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    labels: {
                        color: "#aab6d0"
                    }
                }
            },

            scales: {
                x: {
                    ticks: {
                        color: "#8d9bb8"
                    },
                    grid: {
                        color: "rgba(255,255,255,0.05)"
                    }
                },

                y: {
                    beginAtZero: true,
                    ticks: {
                        color: "#8d9bb8",
                        precision: 0
                    },
                    grid: {
                        color: "rgba(255,255,255,0.05)"
                    }
                }
            }
        }
    });
}
