document.getElementById('sendBtn').addEventListener('click', async () => {
    const clientId = document.getElementById('clientId').value;
    const deviceType = document.getElementById('deviceType').value;
    const selector = document.getElementById('selector').value;
    const property = document.getElementById('property').value;
    const value = document.getElementById('value').value;
    const statusMsg = document.getElementById('statusMsg');
    
    // Emulate timestamp parsing exactly as requested by backend
    // Need ISO string with Z timezone marker for simplicity if requested
    const timestamp = new Date().toISOString();
    
    const event = {
        clientId: clientId,
        deviceType: deviceType,
        timestamp: timestamp,
        changes: [
            {
                selector: selector,
                property: property,
                value: value
            }
        ]
    };
    
    statusMsg.textContent = 'Sending event...';
    statusMsg.style.color = '#fff';
    
    try {
        const response = await fetch('/events', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(event)
        });
        
        if (!response.ok) {
            const err = await response.json();
            statusMsg.textContent = 'Error: ' + err.error;
            statusMsg.style.color = '#f44336';
            return;
        }
        
        statusMsg.textContent = 'Event processed deterministically.';
        statusMsg.style.color = '#4CAF50';
        
        // Immediate refresh
        const cssLink = document.getElementById('dynamic-css');
        cssLink.href = '/output/reconciled.css?v=' + new Date().getTime();
        if (window.fetchTimeline) window.fetchTimeline();
        
    } catch (err) {
        statusMsg.textContent = 'Failed to connect to engine.';
        statusMsg.style.color = '#f44336';
    }
});
