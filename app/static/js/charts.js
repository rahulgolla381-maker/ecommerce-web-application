/**
 * E-Commerce Admin Dashboard Charts
 * Integrates Chart.js for data visualization.
 */

document.addEventListener("DOMContentLoaded", function () {
    // 1. Retrieve the chart data injected into the DOM
    const dataContainer = document.getElementById("chart-data-payload");
    if (!dataContainer) {
        console.warn("Chart data container not found. Skipping chart rendering.");
        return;
    }

    let chartData;
    try {
        chartData = JSON.parse(dataContainer.textContent);
    } catch (e) {
        console.error("Failed to parse chart data JSON:", e);
        return;
    }

    const primaryColor = "#0d233a";
    const primaryHover = "#173d63";
    const accentColor = "#f39c12";
    const borderGray = "#dee2e6";
    const lightGray = "#f8f9fa";

    // Common Chart Configuration Options
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'top',
                labels: {
                    font: {
                        family: "'Inter', sans-serif",
                        size: 11
                    }
                }
            }
        }
    };

    // ==========================================
    // Chart 1: Products by Category (Doughnut)
    // ==========================================
    const categoryCtx = document.getElementById("categoryChart");
    if (categoryCtx) {
        new Chart(categoryCtx, {
            type: "doughnut",
            data: {
                labels: chartData.categories,
                datasets: [{
                    label: "Number of Products",
                    data: chartData.category_counts,
                    backgroundColor: [
                        "#0d233a", // Dark Blue
                        "#f39c12", // Gold Accent
                        "#20c997", // Teal
                        "#6c757d", // Gray
                        "#6f42c1", // Purple
                        "#fd7e14"  // Orange
                    ],
                    borderWidth: 2,
                    borderColor: "#ffffff"
                }]
            },
            options: {
                ...commonOptions,
                plugins: {
                    ...commonOptions.plugins,
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 15,
                            usePointStyle: true
                        }
                    }
                }
            }
        });
    }

    // ==========================================
    // Chart 2: Orders & Revenue Overview (Line/Bar)
    // ==========================================
    const ordersCtx = document.getElementById("ordersChart");
    if (ordersCtx) {
        // Fallback for when there are no orders
        const labels = chartData.dates.length > 0 ? chartData.dates : ["No Data"];
        const revenues = chartData.revenues.length > 0 ? chartData.revenues : [0];
        const counts = chartData.order_counts.length > 0 ? chartData.order_counts : [0];

        new Chart(ordersCtx, {
            type: "line",
            data: {
                labels: labels,
                datasets: [
                    {
                        label: "Revenue ($)",
                        data: revenues,
                        borderColor: accentColor,
                        backgroundColor: "rgba(243, 156, 18, 0.1)",
                        borderWidth: 3,
                        tension: 0.3,
                        fill: true,
                        yAxisID: "y-revenue"
                    },
                    {
                        label: "Orders Count",
                        data: counts,
                        borderColor: primaryColor,
                        backgroundColor: "rgba(13, 35, 58, 0.1)",
                        borderWidth: 3,
                        tension: 0.3,
                        fill: false,
                        yAxisID: "y-orders",
                        borderDash: [5, 5]
                    }
                ]
            },
            options: {
                ...commonOptions,
                scales: {
                    x: {
                        grid: {
                            display: false
                        },
                        ticks: {
                            font: {
                                family: "'Inter', sans-serif"
                            }
                        }
                    },
                    "y-revenue": {
                        type: "linear",
                        display: true,
                        position: "left",
                        title: {
                            display: true,
                            text: "Revenue ($)",
                            font: {
                                weight: "bold"
                            }
                        },
                        grid: {
                            color: borderGray
                        }
                    },
                    "y-orders": {
                        type: "linear",
                        display: true,
                        position: "right",
                        title: {
                            display: true,
                            text: "Order Count",
                            font: {
                                weight: "bold"
                            }
                        },
                        grid: {
                            drawOnChartArea: false // prevent grid lines overlap
                        },
                        ticks: {
                            stepSize: 1,
                            precision: 0
                        }
                    }
                }
            }
        });
    }
});
