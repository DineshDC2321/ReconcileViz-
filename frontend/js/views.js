// ==================================================
// VIEW LOGIC
// ==================================================
class Views {
    static init() {
        AppState.subscribe(this.renderDashboard.bind(this));
        AppState.subscribe(this.renderEventsTable.bind(this));
        AppState.subscribe(this.renderAuditLog.bind(this));
        AppState.subscribe(this.renderConflicts.bind(this));
        AppState.subscribe(this.renderCssOutput.bind(this));
        AppState.subscribe(this.updateLivePreview.bind(this));
        
        this.setupEditor();
        this.setupPreviewResizer();
    }

    // --------------------------------------------------
    // Dashboard
    static renderDashboard({ logs }) {
        UI.updateMetric('metric-events', logs.length);
        
        const conflicts = logs.filter(l => l.decision === 'OVERRIDDEN' || l.decision === 'REJECTED').length;
        UI.updateMetric('metric-conflicts', conflicts);
        
        const resolved = logs.filter(l => l.decision === 'APPLIED' || l.decision === 'OVERRIDDEN').length;
        UI.updateMetric('metric-resolved', resolved);
        
        const rejected = logs.filter(l => l.decision === 'REJECTED').length;
        UI.updateMetric('metric-rejected', rejected);
    }

    // --------------------------------------------------
    // Event Stream
    static renderEventsTable({ logs }) {
        const tbody = document.getElementById('events-tbody');
        if (!tbody) return;
        
        tbody.innerHTML = logs.slice().reverse().slice(0, 50).map(log => {
            let badgeClass = 'badge-neutral';
            if (log.decision === 'APPLIED') badgeClass = 'badge-success';
            if (log.decision === 'OVERRIDDEN') badgeClass = 'badge-warning';
            if (log.decision === 'REJECTED') badgeClass = 'badge-error';
            
            return `
                <tr>
                    <td>${UI.formatTime(log.resolved_at)}</td>
                    <td><span class="badge badge-neutral">${UI.escapeHtml(log.event_client_id)}</span></td>
                    <td>${UI.escapeHtml(log.device_type.toUpperCase())}</td>
                    <td style="font-family:var(--font-mono)">${UI.escapeHtml(log.selector)}</td>
                    <td style="font-family:var(--font-mono)">${UI.escapeHtml(log.property)}: ${UI.escapeHtml(log.final_value || '(rejected)')}</td>
                    <td><span class="badge ${badgeClass}">${log.decision}</span></td>
                </tr>
            `;
        }).join('');
    }

    // --------------------------------------------------
    // Audit Log
    static renderAuditLog({ logs }) {
        const tbody = document.getElementById('audit-tbody');
        if (!tbody) return;
        
        tbody.innerHTML = logs.slice().reverse().map(log => {
            return `
                <tr>
                    <td>#${log.event_id}</td>
                    <td>${log.decision}</td>
                    <td>${UI.escapeHtml(log.winning_client_id || '-')}</td>
                    <td style="color:var(--text-secondary)">${UI.escapeHtml(log.reason)}</td>
                    <td style="font-family:var(--font-mono)">${UI.escapeHtml(log.final_value || '-')}</td>
                    <td>${UI.formatTime(log.resolved_at)}</td>
                </tr>
            `;
        }).join('');
    }

    // --------------------------------------------------
    // Conflicts
    static renderConflicts({ logs }) {
        const container = document.getElementById('conflicts-container');
        if (!container) return;
        
        const conflicts = logs.slice().reverse().filter(l => l.decision === 'OVERRIDDEN' || l.decision === 'REJECTED');
        
        if (conflicts.length === 0) {
            container.innerHTML = `<div style="text-align:center; color:var(--text-muted); padding: 40px;">NO ACTIVE CONFLICTS <br> ✓ SYSTEM STABLE</div>`;
            return;
        }

        container.innerHTML = conflicts.map(c => `
            <div class="card" style="margin-bottom: var(--space-4);">
                <div style="display:flex; justify-content:space-between; margin-bottom:var(--space-3);">
                    <div style="font-family:var(--font-mono); color:var(--accent-warning);">⚡ CONFLICT #${c.event_id}</div>
                    <div class="badge badge-warning">${c.decision}</div>
                </div>
                <div style="font-family:var(--font-mono); margin-bottom:var(--space-4); font-size:13px;">
                    ${UI.escapeHtml(c.selector)} { ${UI.escapeHtml(c.property)} }
                </div>
                <div style="display:flex; justify-content:space-between; align-items:center; background:var(--surface); padding:var(--space-3); border-radius:var(--radius-sm); margin-bottom:var(--space-3);">
                    <div>
                        <div style="font-size:11px; color:var(--text-secondary); margin-bottom:4px;">ATTEMPTED BY</div>
                        <div style="font-weight:bold;">${UI.escapeHtml(c.event_client_id)} (${UI.escapeHtml(c.device_type)})</div>
                    </div>
                    <div style="color:var(--text-muted);">VS</div>
                    <div style="text-align:right;">
                        <div style="font-size:11px; color:var(--text-secondary); margin-bottom:4px;">WINNER</div>
                        <div style="font-weight:bold; color:var(--accent-success);">${UI.escapeHtml(c.winning_client_id || 'REJECTED')}</div>
                    </div>
                </div>
                <div style="font-size:12px; color:var(--text-secondary);">Reason: ${UI.escapeHtml(c.reason)}</div>
            </div>
        `).join('');
    }

    // --------------------------------------------------
    // CSS Output
    static renderCssOutput({ css }) {
        const block = document.getElementById('css-output-block');
        if (block) {
            block.textContent = css || '/* No CSS Generated Yet */';
        }
    }

    // --------------------------------------------------
    // Live Editor / Preview
    static updateLivePreview({ css }) {
        let styleTag = document.getElementById('reconciled-dynamic-css');
        if (!styleTag) {
            styleTag = document.createElement('style');
            styleTag.id = 'reconciled-dynamic-css';
            document.head.appendChild(styleTag);
        }
        styleTag.textContent = css;
    }

    static setupEditor() {
        const btn = document.getElementById('btn-send-event');
        if (!btn) return;
        
        btn.addEventListener('click', async () => {
            const btnOriginal = btn.textContent;
            btn.textContent = 'SENDING...';
            btn.disabled = true;

            const clientId = document.getElementById('input-client').value;
            const deviceType = document.getElementById('input-device').value;
            const selector = document.getElementById('input-selector').value;
            const property = document.getElementById('input-property').value;
            const value = document.getElementById('input-value').value;

            try {
                await ApiService.sendEvent(clientId, deviceType, selector, property, value);
                UI.showToast('Event Processed Deterministically', 'success');
                await AppState.refresh();
            } catch (err) {
                UI.showToast(err.message, 'error');
            } finally {
                btn.textContent = btnOriginal;
                btn.disabled = false;
            }
        });
    }

    static setupPreviewResizer() {
        const frame = document.getElementById('preview-frame');
        const btns = document.querySelectorAll('.btn-device-view');
        if(!frame || btns.length === 0) return;

        btns.forEach(btn => {
            btn.addEventListener('click', () => {
                btns.forEach(b => b.classList.remove('btn-primary'));
                btns.forEach(b => b.classList.add('btn-secondary'));
                
                btn.classList.remove('btn-secondary');
                btn.classList.add('btn-primary');

                const view = btn.getAttribute('data-view');
                if (view === 'MOBILE') { frame.style.maxWidth = '390px'; }
                if (view === 'TABLET') { frame.style.maxWidth = '768px'; }
                if (view === 'DESKTOP') { frame.style.maxWidth = '100%'; }
            });
        });
    }
}
