"""
Log Monitor Service - Core monitoring logic
Monitors log files for errors and sends Telegram notifications
"""

import os
import re
import json
import time
import requests
from datetime import datetime
from pathlib import Path


class LogMonitorService:
    """Main service class for monitoring log files and sending notifications"""
    
    def __init__(self, config_path='config.json'):
        """Initialize the log monitor service
        
        Args:
            config_path: Path to the configuration JSON file
        """
        self.config = self._load_config(config_path)
        self.state_file = '.logstate'
        self.file_positions = self._load_state()
        self.running = False
        
    def _load_config(self, config_path):
        """Load configuration from JSON file
        
        Args:
            config_path: Path to config file
            
        Returns:
            dict: Configuration dictionary
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            raise
            
    def _load_state(self):
        """Load the last read positions for each file
        
        Returns:
            dict: File positions {filename: position}
        """
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading state: {e}")
                return {}
        return {}
        
    def _save_state(self):
        """Save current file positions to state file"""
        try:
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(self.file_positions, f, indent=2)
        except Exception as e:
            print(f"Error saving state: {e}")
            
    def _get_log_files(self):
        """Get list of log files to monitor
        
        Returns:
            list: List of Path objects for log files
        """
        log_dir = Path(self.config['log_directory'])
        if not log_dir.exists():
            print(f"Warning: Log directory does not exist: {log_dir}")
            return []
            
        extensions = self.config['log_file_extensions']
        scan_subdirs = self.config.get('scan_subdirectories', False)
        log_files = []
        
        for ext in extensions:
            if scan_subdirs:
                log_files.extend(log_dir.glob(f'**/*{ext}'))
            else:
                log_files.extend(log_dir.glob(f'*{ext}'))
            
        return log_files
        
    def _check_error_patterns(self, line):
        """Check if a line matches any error patterns
        
        Args:
            line: Line of text to check
            
        Returns:
            str or None: Matched pattern or None
        """
        patterns = self.config['error_patterns']
        for pattern in patterns:
            if re.search(pattern, line, re.IGNORECASE):
                return pattern
        return None
        
    def _send_telegram_notification(self, file_path, line_number, line_content, error_type):
        """Send notification to Telegram
        
        Args:
            file_path: Path to the log file
            line_number: Line number where error was found
            line_content: Content of the error line
            error_type: Type of error detected
        """
        bot_token = self.config['telegram_bot_token']
        chat_id = self.config['telegram_chat_id']
        
        # Check if token and chat_id are configured
        if 'YOUR_BOT_TOKEN' in bot_token or 'YOUR_CHAT_ID' in chat_id:
            print("Warning: Telegram bot not configured. Skipping notification.")
            print(f"  File: {file_path}")
            print(f"  Line {line_number}: {line_content.strip()}")
            return
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        message = f"""🔔 <b>Log Monitor Alert</b>

⚠️ <b>{error_type}</b> обнаружена в логах

📁 <b>Файл:</b> {os.path.basename(file_path)}
🕐 <b>Время:</b> {timestamp}
🚨 <b>Уровень:</b> {error_type}

📝 <b>Сообщение:</b>
<code>{line_content.strip()}</code>

Строка #{line_number}
"""
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            'chat_id': chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                print(f"✓ Notification sent for {os.path.basename(file_path)}, line {line_number}")
            else:
                print(f"✗ Failed to send notification: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"✗ Error sending notification: {e}")
            
    def _detect_encoding(self, file_path):
        """Detect file encoding by trying common ones
        
        Args:
            file_path: Path to the file
            
        Returns:
            str: Detected encoding name
        """
        encodings_to_try = ['utf-8', 'utf-16', 'utf-16-le', 'utf-16-be', 'cp1251', 'latin-1']
        
        for encoding in encodings_to_try:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    # Try to read first few lines
                    for _ in range(10):
                        line = f.readline()
                        if not line:
                            break
                    return encoding
            except (UnicodeDecodeError, UnicodeError):
                continue
        
        # Fallback to utf-8 with error handling
        return 'utf-8'

    def _process_log_file(self, file_path):
        """Process a single log file for new errors
        
        Args:
            file_path: Path object for the log file
        """
        file_str = str(file_path)
        
        try:
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Get last known position
            last_position = self.file_positions.get(file_str, 0)
            
            # If file is smaller than last position, it was rotated/truncated
            if file_size < last_position:
                last_position = 0
                
            # Only process if there's new content
            if file_size > last_position:
                # Detect encoding
                encoding = self._detect_encoding(file_path)
                print(f"    Detected encoding for {file_path.name}: {encoding}")
                
                with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
                    # Seek to last position
                    f.seek(last_position)
                    
                    # Read new lines
                    line_number = sum(1 for _ in open(file_path, 'r', encoding=encoding, errors='ignore'))
                    f.seek(last_position)
                    
                    for line in f:
                        # Skip empty lines or lines with just null bytes (common in UTF-16 issues)
                        if not line.strip() or line.replace('\x00', '').strip() == '':
                            continue
                            
                        error_type = self._check_error_patterns(line)
                        if error_type:
                            print(f"    [ERROR] Found pattern '{error_type}' in {file_path.name}")
                            self._send_telegram_notification(
                                file_path,
                                line_number,
                                line,
                                error_type
                            )
                        line_number += 1
                    
                    # Update position
                    self.file_positions[file_str] = f.tell()
                    
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            
    def run_once(self):
        """Run one iteration of log monitoring"""
        log_files = self._get_log_files()
        
        if not log_files:
            print(f"No log files found in {self.config['log_directory']}")
            return
            
        print(f"Monitoring {len(log_files)} log file(s)...")
        
        for log_file in log_files:
            self._process_log_file(log_file)
            
        self._save_state()
        
    def run(self):
        """Run the monitoring service continuously"""
        self.running = True
        interval = self.config['check_interval_seconds']
        
        print(f"Log Monitor Service started")
        print(f"Monitoring directory: {self.config['log_directory']}")
        print(f"Check interval: {interval} seconds")
        print(f"Press Ctrl+C to stop")
        
        try:
            while self.running:
                self.run_once()
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\nStopping service...")
            self.running = False
            
    def stop(self):
        """Stop the monitoring service"""
        self.running = False
        print("Service stopped")


if __name__ == '__main__':
    # Test mode
    service = LogMonitorService()
    service.run()
