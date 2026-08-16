// Main entry point
document.addEventListener('DOMContentLoaded', () => {
    // Initial fetch of timeline
    if (window.fetchTimeline) {
        window.fetchTimeline();
    }
    
    // Auto-refresh timeline & CSS every 3 seconds
    setInterval(() => {
        if (window.fetchTimeline) window.fetchTimeline();
        const cssLink = document.getElementById('dynamic-css');
        if (cssLink) {
            cssLink.href = '/output/reconciled.css?v=' + new Date().getTime();
        }
    }, 3000);
});
