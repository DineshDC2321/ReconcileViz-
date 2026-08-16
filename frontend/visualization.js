window.fetchTimeline = async function() {
    try {
        const response = await fetch('/audit');
        const logs = await response.json();
        
        const container = document.getElementById('audit-log-container');
        container.innerHTML = '';
        
        // Reverse array to show newest first
        logs.reverse().forEach(log => {
            const entry = document.createElement('div');
            entry.className = 'audit-entry';
            
            let statusClass = '';
            if (log.decision === 'REJECTED') statusClass = 'rejected';
            else if (log.decision === 'OVERRIDDEN') statusClass = 'overridden';
            
            entry.classList.add(statusClass);
            
            // Format time nicely
            const ts = new Date(log.resolved_at).toLocaleTimeString();
            
            // Reconstruct visually
            let html = `
                <div class="audit-header">
                    <span>Event #${log.event_id}</span>
                    <span>${ts}</span>
                </div>
                <div style="margin-bottom: 5px;">
                    <strong>[${log.decision}]</strong> ${log.selector} { ${log.property} }
                </div>
                <div style="font-size: 0.8rem; color:#bbb;">
                    Source: ${log.device_type.toUpperCase()} | Client: ${log.event_client_id}
                </div>
            `;
            
            if (log.decision !== 'REJECTED') {
                 html += `<div class="audit-winner">WINNER: ${log.winning_client_id} (Value: ${log.final_value})</div>`;
            }
            
            html += `<div class="audit-reason">Reason: ${log.reason}</div>`;
            
            entry.innerHTML = html;
            container.appendChild(entry);
        });
        
    } catch(err) {
        console.error('Failed to fetch timeline:', err);
    }
}
