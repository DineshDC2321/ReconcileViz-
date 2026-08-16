// ==================================================
// UI UTILITIES
// ==================================================
class UI {
    static showToast(message, type = 'success') {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = 'toast';
        
        let icon = '✓';
        let color = 'var(--accent-success)';
        if (type === 'error') { icon = '×'; color = 'var(--accent-error)'; }
        if (type === 'warning') { icon = '⚡'; color = 'var(--accent-warning)'; }

        toast.innerHTML = `
            <span style="color: ${color}; font-weight: bold; font-size: 16px;">${icon}</span>
            <span>${message}</span>
        `;

        container.appendChild(toast);

        setTimeout(() => {
            toast.classList.add('closing');
            toast.addEventListener('animationend', () => toast.remove());
        }, 4000);
    }

    static updateMetric(id, value) {
        const el = document.getElementById(id);
        if (el && el.textContent != value) {
            el.textContent = value;
            // Subtle pulse animation
            el.style.animation = 'none';
            el.offsetHeight; /* trigger reflow */
            el.style.animation = 'pulseSubtle 300ms ease-out';
        }
    }

    static escapeHtml(unsafe) {
        if (!unsafe) return "";
        return unsafe
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    static formatTime(isoString) {
        const d = new Date(isoString);
        return d.toLocaleTimeString([], { hour12: false });
    }
}
