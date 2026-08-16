// ==================================================
// API SERVICE
// ==================================================
class ApiService {
    static async fetchAuditLogs() {
        try {
            const response = await fetch('/audit');
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (error) {
            console.error("Failed to fetch audit logs:", error);
            return [];
        }
    }

    static async fetchCss() {
        try {
            // Cache busting
            const response = await fetch('/output/reconciled.css?v=' + Date.now());
            if (!response.ok) return "";
            return await response.text();
        } catch (error) {
            console.error("Failed to fetch CSS:", error);
            return "";
        }
    }

    static async sendEvent(clientId, deviceType, selector, property, value) {
        const eventPayload = {
            clientId,
            deviceType,
            timestamp: new Date().toISOString(),
            changes: [
                { selector, property, value }
            ]
        };

        const response = await fetch('/events', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(eventPayload)
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Failed to process event');
        }

        return await response.json();
    }
}
