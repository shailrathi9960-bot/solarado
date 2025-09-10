document.addEventListener('DOMContentLoaded', function() {
    const kpiValues = document.querySelectorAll('.kpi-value');

    function animateValue(element, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            element.innerText = Math.floor(progress * (end - start) + start);
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }

    kpiValues.forEach(kpiValue => {
        const initialValue = parseInt(kpiValue.innerText, 10);
        // Animate from 0 to the initial value on page load
        animateValue(kpiValue, 0, initialValue, 1000);
    });

    // Simulate real-time updates every 5 seconds
    setInterval(() => {
        kpiValues.forEach(kpiValue => {
            const oldValue = parseInt(kpiValue.innerText, 10);
            const newValue = oldValue + Math.floor(Math.random() * 200) - 100;
            animateValue(kpiValue, oldValue, newValue, 300);
        });
    }, 5000);
});
