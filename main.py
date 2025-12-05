# Copyright (c) 2025 Serik Muftakhidinov
# All rights reserved.

"""
Log Monitor Service - Main Entry Point
Can run as console application or Windows Service
"""

import sys
import os


def run_console():
    """Run as console application"""
    from log_monitor_service import LogMonitorService
    
    print("=" * 60)
    print("Log Monitor Service - Console Mode")
    print("=" * 60)
    print()
    
    try:
        service = LogMonitorService('config.json')
        service.run()
    except FileNotFoundError:
        print("ERROR: config.json not found!")
        print("Please create a config.json file in the same directory.")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nService stopped by user")
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)


def run_service():
    """Run as Windows Service"""
    from windows_service import LogMonitorWindowsService
    import win32serviceutil
    import servicemanager
    
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(LogMonitorWindowsService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(LogMonitorWindowsService)


if __name__ == '__main__':
    # Check if running as service or console
    if '--service' in sys.argv:
        # Remove the --service flag before passing to service handler
        sys.argv.remove('--service')
        run_service()
    else:
        run_console()
