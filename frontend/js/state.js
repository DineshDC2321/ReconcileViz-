// ==================================================
// GLOBAL STATE MANAGER
// ==================================================
class AppState {
    static logs = [];
    static css = "";
    static listeners = [];

    static subscribe(callback) {
        this.listeners.push(callback);
    }

    static notify() {
        this.listeners.forEach(cb => cb({ logs: this.logs, css: this.css }));
    }

    static async refresh() {
        const newLogs = await ApiService.fetchAuditLogs();
        const newCss = await ApiService.fetchCss();
        
        let changed = false;
        
        // Simple check to avoid unnecessary re-renders if length matches
        // In a real app, you'd check deeply or use IDs.
        if (newLogs.length !== this.logs.length) {
            this.logs = newLogs;
            changed = true;
        }

        if (newCss !== this.css) {
            this.css = newCss;
            changed = true;
        }

        if (changed) {
            this.notify();
        }
    }
}
