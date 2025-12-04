"""
Web Management Interface for Log Monitor Service
Provides REST API and web UI for service management
"""

import os
import json
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
from log_monitor_service import LogMonitorService

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Global service instance
monitor_service = None
service_thread = None
service_running = False
error_history = []
MAX_HISTORY = 100


def start_monitoring():
    """Start the monitoring service in background thread"""
    global monitor_service, service_running
    
    if not service_running:
        monitor_service = LogMonitorService('config.json')
        service_running = True
        
        # Override the notification method to save to history
        original_send = monitor_service._send_telegram_notification
        
        def send_with_history(file_path, line_number, line_content, error_type):
            # Save to history
            error_history.insert(0, {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'file': os.path.basename(file_path),
                'line': line_number,
                'type': error_type,
                'message': line_content.strip()
            })
            # Keep only last MAX_HISTORY items
            if len(error_history) > MAX_HISTORY:
                error_history.pop()
            
            # Call original method
            original_send(file_path, line_number, line_content, error_type)
        
        monitor_service._send_telegram_notification = send_with_history
        monitor_service.run()


def stop_monitoring():
    """Stop the monitoring service"""
    global monitor_service, service_running
    
    if monitor_service:
        monitor_service.stop()
        service_running = False


@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('index.html')


@app.route('/api/status')
def get_status():
    """Get current service status"""
    global service_running, monitor_service
    
    status_data = {
        'running': service_running,
        'last_check': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'errors_found': len(error_history),
        'monitored_files': 0
    }
    
    if monitor_service:
        log_files = monitor_service._get_log_files()
        status_data['monitored_files'] = len(log_files)
    
    return jsonify(status_data)


@app.route('/api/config', methods=['GET', 'POST'])
def manage_config():
    """Get or update configuration"""
    config_file = 'config.json'
    
    if request.method == 'GET':
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            return jsonify(config)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    elif request.method == 'POST':
        try:
            new_config = request.json
            
            # Validate required fields
            required_fields = ['log_directory', 'telegram_bot_token', 'telegram_chat_id']
            for field in required_fields:
                if field not in new_config:
                    return jsonify({'error': f'Missing field: {field}'}), 400
            
            # Save configuration
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(new_config, f, indent=2)
            
            return jsonify({'success': True, 'message': 'Configuration saved'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500


@app.route('/api/service/start', methods=['POST'])
def start_service():
    """Start the monitoring service"""
    global service_thread, service_running
    
    if service_running:
        return jsonify({'error': 'Service already running'}), 400
    
    try:
        service_thread = threading.Thread(target=start_monitoring, daemon=True)
        service_thread.start()
        return jsonify({'success': True, 'message': 'Service started'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/service/stop', methods=['POST'])
def stop_service():
    """Stop the monitoring service"""
    global service_running
    
    if not service_running:
        return jsonify({'error': 'Service not running'}), 400
    
    try:
        stop_monitoring()
        return jsonify({'success': True, 'message': 'Service stopped'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/errors')
def get_errors():
    """Get error history"""
    limit = request.args.get('limit', 50, type=int)
    return jsonify(error_history[:limit])


@app.route('/api/test-notification', methods=['POST'])
def test_notification():
    """Send a test notification to Telegram"""
    try:
        import requests as req
        
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        bot_token = config['telegram_bot_token']
        chat_id = config['telegram_chat_id']
        
        if 'YOUR_BOT_TOKEN' in bot_token or 'YOUR_CHAT_ID' in chat_id:
            return jsonify({'error': 'Please configure Telegram credentials first'}), 400
        
        message = """🔔 <b>Test Notification</b>

✅ Log Monitor Service is working correctly!

This is a test message from the web interface.

Time: {}""".format(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            'chat_id': chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        response = req.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            return jsonify({'success': True, 'message': 'Test notification sent!'})
        else:
            return jsonify({'error': f'Failed: {response.text}'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats')
def get_stats():
    """Get service statistics"""
    # Count errors by type
    error_types = {}
    for error in error_history:
        error_type = error['type']
        error_types[error_type] = error_types.get(error_type, 0) + 1
    
    return jsonify({
        'total_errors': len(error_history),
        'by_type': error_types,
        'recent_errors': error_history[:10]
    })


@app.route('/api/debug-scan')
def debug_scan():
    """Debug endpoint to see what files are being scanned"""
    if not monitor_service:
        return jsonify({'error': 'Monitor service not running'}), 400
    
    log_files = monitor_service._get_log_files()
    
    debug_info = {
        'config_dir': monitor_service.config['log_directory'],
        'scan_subdirs': monitor_service.config.get('scan_subdirectories', False),
        'extensions': monitor_service.config['log_file_extensions'],
        'total_files_found': len(log_files),
        'files': []
    }
    
    for file_path in log_files:
        file_info = {
            'name': file_path.name,
            'full_path': str(file_path),
            'size_bytes': file_path.stat().st_size if file_path.exists() else 0,
            'last_position': monitor_service.file_positions.get(str(file_path), 0)
        }
        debug_info['files'].append(file_info)
    
    return jsonify(debug_info)


def run_web_server(host='0.0.0.0', port=5000):
    """Run the web server"""
    print(f"Starting Log Monitor Web Interface on http://{host}:{port}")
    print(f"Open your browser and navigate to: http://localhost:{port}")
    app.run(host=host, port=port, debug=False, threaded=True)


if __name__ == '__main__':
    run_web_server()
