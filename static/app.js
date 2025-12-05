// API endpoints
const API_BASE = '';

// Tab switching
function showTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    // Remove active from all buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });

    // Show selected tab
    document.getElementById(tabName).classList.add('active');

    // Activate button
    event.target.classList.add('active');

    // Load data for the tab
    if (tabName === 'dashboard') {
        refreshStatus();
        loadRecentErrors();
    } else if (tabName === 'config') {
        loadConfig();
    } else if (tabName === 'errors') {
        loadErrorHistory();
    }
}

// Service Control
async function startService() {
    try {
        const response = await fetch(`${API_BASE}/api/service/start`, {
            method: 'POST'
        });
        const data = await response.json();

        if (data.success) {
            showAlert('Service started successfully!', 'success');
            setTimeout(refreshStatus, 1000);
        } else {
            showAlert(data.error || 'Failed to start service', 'error');
        }
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function stopService() {
    try {
        const response = await fetch(`${API_BASE}/api/service/stop`, {
            method: 'POST'
        });
        const data = await response.json();

        if (data.success) {
            showAlert('Service stopped successfully!', 'success');
            setTimeout(refreshStatus, 1000);
        } else {
            showAlert(data.error || 'Failed to stop service', 'error');
        }
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function refreshStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/status`);
        const data = await response.json();

        // Update status indicator
        const statusDot = document.querySelector('.status-dot');
        const statusText = document.getElementById('statusText');

        if (data.running) {
            statusDot.className = 'status-dot running';
            statusText.textContent = 'Running';
            statusText.style.color = 'var(--success-color)';
        } else {
            statusDot.className = 'status-dot stopped';
            statusText.textContent = 'Stopped';
            statusText.style.color = 'var(--danger-color)';
        }

        // Update stats
        document.getElementById('monitoredFiles').textContent = data.monitored_files;
        document.getElementById('errorsFound').textContent = data.errors_found;
        document.getElementById('lastCheck').textContent = formatTime(data.last_check);

    } catch (error) {
        console.error('Failed to refresh status:', error);
    }
}

// Configuration
async function loadConfig() {
    try {
        const response = await fetch(`${API_BASE}/api/config`);
        const config = await response.json();

        document.getElementById('logDirectory').value = config.log_directory;
        document.getElementById('scanSubdirectories').checked = config.scan_subdirectories || false;
        document.getElementById('checkInterval').value = config.check_interval_seconds;
        document.getElementById('botToken').value = config.telegram_bot_token;
        document.getElementById('chatId').value = config.telegram_chat_id;
        document.getElementById('errorPatterns').value = config.error_patterns.join('\n');
        document.getElementById('fileExtensions').value = config.log_file_extensions.join(', ');

    } catch (error) {
        showAlert('Failed to load configuration: ' + error.message, 'error');
    }
}

async function saveConfig(event) {
    event.preventDefault();

    try {
        const form = document.getElementById('configForm');
        const formData = new FormData(form);

        const config = {
            log_directory: formData.get('log_directory'),
            scan_subdirectories: document.getElementById('scanSubdirectories').checked,
            check_interval_seconds: parseInt(formData.get('check_interval_seconds')),
            telegram_bot_token: formData.get('telegram_bot_token'),
            telegram_chat_id: formData.get('telegram_chat_id'),
            error_patterns: formData.get('error_patterns').split('\n').filter(p => p.trim()),
            log_file_extensions: formData.get('log_file_extensions').split(',').map(e => e.trim())
        };

        const response = await fetch(`${API_BASE}/api/config`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(config)
        });

        const data = await response.json();

        if (data.success) {
            showAlert('Configuration saved successfully! Restart the service for changes to take effect.', 'success');
        } else {
            showAlert(data.error || 'Failed to save configuration', 'error');
        }

    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function testNotification() {
    try {
        showAlert('Sending test notification...', 'success');

        const response = await fetch(`${API_BASE}/api/test-notification`, {
            method: 'POST'
        });
        const data = await response.json();

        if (data.success) {
            showAlert('Test notification sent! Check your Telegram.', 'success');
        } else {
            showAlert(data.error || 'Failed to send test notification', 'error');
        }

    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

// Error History
async function loadRecentErrors() {
    try {
        const response = await fetch(`${API_BASE}/api/errors?limit=5`);
        const errors = await response.json();

        const container = document.getElementById('recentErrors');

        if (errors.length === 0) {
            container.innerHTML = '<p class="text-muted">No errors detected yet</p>';
            return;
        }

        container.innerHTML = errors.map(error => createErrorHTML(error)).join('');

    } catch (error) {
        console.error('Failed to load recent errors:', error);
    }
}

async function loadErrorHistory() {
    try {
        const response = await fetch(`${API_BASE}/api/errors?limit=100`);
        const errors = await response.json();

        const container = document.getElementById('errorHistory');

        if (errors.length === 0) {
            container.innerHTML = '<p class="text-muted">No errors in history</p>';
            return;
        }

        container.innerHTML = errors.map(error => createErrorHTML(error)).join('');

    } catch (error) {
        container.innerHTML = '<p class="text-muted">Failed to load error history</p>';
    }
}

// Helpers
function createErrorHTML(error) {
    return `
        <div class="error-item">
            <div class="error-header">
                <span class="error-type">${escapeHtml(error.type)}</span>
                <span class="error-time">${escapeHtml(error.timestamp)}</span>
            </div>
            <div class="error-file">📁 ${escapeHtml(error.file)} (line ${error.line})</div>
            <div class="error-message">${escapeHtml(error.message)}</div>
        </div>
    `;
}

function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;

    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);

    setTimeout(() => alertDiv.remove(), 5000);
}

function formatTime(timeStr) {
    try {
        const time = timeStr.split(' ')[1];
        return time || timeStr;
    } catch {
        return timeStr;
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Auto-refresh status every 5 seconds
setInterval(() => {
    if (document.getElementById('dashboard').classList.contains('active')) {
        refreshStatus();
        loadRecentErrors();
    }
}, 5000);

// Initial load
document.addEventListener('DOMContentLoaded', () => {
    refreshStatus();
    loadRecentErrors();
});
