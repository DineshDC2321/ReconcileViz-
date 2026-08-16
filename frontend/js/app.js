// ==================================================
// APP ORCHESTRATION & ROUTING
// ==================================================
document.addEventListener('DOMContentLoaded', () => {
    // 1. Navigation Setup
    const navItems = document.querySelectorAll('.nav-item');
    const views = document.querySelectorAll('.view');
    const topbarTitle = document.getElementById('topbar-title');

    navItems.forEach(item => {
        item.addEventListener('click', () => {
            // Update active nav
            navItems.forEach(n => n.classList.remove('active'));
            item.classList.add('active');

            // Switch view
            const targetViewId = item.getAttribute('data-view');
            views.forEach(v => {
                if (v.id === targetViewId) {
                    v.classList.add('active');
                } else {
                    v.classList.remove('active');
                }
            });

            // Update title
            topbarTitle.textContent = item.textContent.trim().toUpperCase();
        });
    });

    // 2. Initialize Views
    Views.init();

    // 3. Start State Polling (every 2 seconds)
    AppState.refresh();
    setInterval(() => {
        AppState.refresh();
    }, 2000);

    // 4. Command Palette (Ctrl+K)
    document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            // Rotate through views for quick nav
            let activeIdx = Array.from(navItems).findIndex(n => n.classList.contains('active'));
            activeIdx = (activeIdx + 1) % navItems.length;
            navItems[activeIdx].click();
        }
    });
});
