# Copyright (c) 2025 Serik Muftakhidinov
# All rights reserved.

"""
Windows Service wrapper for Log Monitor
Allows the log monitor to run as a Windows Service
"""

import sys
import os
import win32serviceutil
import win32service
import win32event
import servicemanager
import socket
import time

from log_monitor_service import LogMonitorService


class LogMonitorWindowsService(win32serviceutil.ServiceFramework):
    """Windows Service wrapper for log monitoring"""
    
    _svc_name_ = 'LogMonitorService'
    _svc_display_name_ = 'Log Monitor Service'
    _svc_description_ = 'Monitors log files for errors and sends Telegram notifications'
    
    def __init__(self, args):
        """Initialize the Windows Service"""
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.stop_event = win32event.CreateEvent(None, 0, 0, None)
        self.monitor_service = None
        socket.setdefaulttimeout(60)
        
    def SvcStop(self):
        """Called when the service is being stopped"""
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.stop_event)
        
        if self.monitor_service:
            self.monitor_service.stop()
            
        self.log_message('Service stopped')
        
    def SvcDoRun(self):
        """Called when the service is started"""
        self.log_message('Service starting...')
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, '')
        )
        
        try:
            self.main()
        except Exception as e:
            self.log_message(f'Service error: {e}')
            
    def log_message(self, message):
        """Log a message to the Windows Event Log
        
        Args:
            message: Message to log
        """
        servicemanager.LogInfoMsg(message)
        
    def main(self):
        """Main service logic"""
        try:
            # Get the directory where the service executable is located
            if getattr(sys, 'frozen', False):
                # Running as compiled executable
                app_dir = os.path.dirname(sys.executable)
            else:
                # Running as script
                app_dir = os.path.dirname(os.path.abspath(__file__))
                
            # Change to application directory
            os.chdir(app_dir)
            
            self.log_message(f'Working directory: {app_dir}')
            
            # Initialize the monitor service
            config_path = os.path.join(app_dir, 'config.json')
            
            if not os.path.exists(config_path):
                self.log_message(f'ERROR: config.json not found at {config_path}')
                return
                
            self.monitor_service = LogMonitorService(config_path)
            self.log_message('Log monitor initialized')
            
            # Run monitoring loop
            interval = self.monitor_service.config['check_interval_seconds']
            
            while True:
                # Check if stop event is set
                rc = win32event.WaitForSingleObject(self.stop_event, interval * 1000)
                
                if rc == win32event.WAIT_OBJECT_0:
                    # Stop event was set
                    break
                    
                # Run one monitoring iteration
                try:
                    self.monitor_service.run_once()
                except Exception as e:
                    self.log_message(f'Monitoring error: {e}')
                    
        except Exception as e:
            self.log_message(f'Fatal error: {e}')


if __name__ == '__main__':
    if len(sys.argv) == 1:
        # No arguments - try to start the service
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(LogMonitorWindowsService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        # Handle service installation/removal commands
        win32serviceutil.HandleCommandLine(LogMonitorWindowsService)
