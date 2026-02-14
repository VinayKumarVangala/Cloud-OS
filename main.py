#!/usr/bin/env python3
"""
CloudOS Main Application Entry Point

This is the main entry point for CloudOS. It initializes all core components,
handles system startup, and manages the application lifecycle.
"""

import sys
import os
import signal
import asyncio
from pathlib import Path
from typing import Optional

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils import get_logger, get_config, CloudOSError, ErrorHandler
from core.system import SystemManager
from core.authentication import AuthenticationManager
from core.sync import SyncManager


class CloudOSApplication:
    """Main CloudOS application class"""
    
    def __init__(self):
        self.logger = get_logger("cloudos.main")
        self.config = get_config()
        self.system_manager: Optional[SystemManager] = None
        self.auth_manager: Optional[AuthenticationManager] = None
        self.sync_manager: Optional[SyncManager] = None
        self.running = False
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle system signals for graceful shutdown"""
        self.logger.info(f"Received signal {signum}, initiating shutdown...")
        self.running = False
    
    async def initialize(self) -> bool:
        """Initialize all CloudOS components"""
        try:
            self.logger.info("Initializing CloudOS...")
            
            # Validate configuration
            missing_config = self.config.validate_required_config()
            if missing_config:
                raise CloudOSError(
                    f"Missing required configuration: {', '.join(missing_config)}",
                    details={"missing_keys": missing_config}
                )
            
            # Initialize system manager
            self.logger.info("Initializing system manager...")
            self.system_manager = SystemManager()
            await self.system_manager.initialize()
            
            # Initialize authentication manager
            self.logger.info("Initializing authentication manager...")
            self.auth_manager = AuthenticationManager()
            await self.auth_manager.initialize()
            
            # Initialize sync manager
            self.logger.info("Initializing sync manager...")
            self.sync_manager = SyncManager()
            await self.sync_manager.initialize()
            
            self.logger.info("CloudOS initialization completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize CloudOS: {str(e)}", exc_info=True)
            return False
    
    async def start(self):
        """Start CloudOS application"""
        try:
            if not await self.initialize():
                self.logger.critical("CloudOS initialization failed, exiting...")
                return False
            
            self.running = True
            self.logger.info("CloudOS started successfully")
            
            # Start background services
            tasks = []
            
            if self.sync_manager:
                tasks.append(asyncio.create_task(self.sync_manager.start_sync_daemon()))
            
            if self.system_manager:
                tasks.append(asyncio.create_task(self.system_manager.start_monitoring()))
            
            # Main application loop
            while self.running:
                await asyncio.sleep(1)
                
                # Check system health
                if self.system_manager and not await self.system_manager.health_check():
                    self.logger.warning("System health check failed")
            
            # Cancel background tasks
            for task in tasks:
                task.cancel()
            
            # Wait for tasks to complete
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error running CloudOS: {str(e)}", exc_info=True)
            return False
    
    async def shutdown(self):
        """Shutdown CloudOS gracefully"""
        try:
            self.logger.info("Shutting down CloudOS...")
            
            # Shutdown sync manager
            if self.sync_manager:
                await self.sync_manager.shutdown()
            
            # Shutdown authentication manager
            if self.auth_manager:
                await self.auth_manager.shutdown()
            
            # Shutdown system manager
            if self.system_manager:
                await self.system_manager.shutdown()
            
            self.logger.info("CloudOS shutdown completed")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {str(e)}", exc_info=True)


async def main():
    """Main application function"""
    app = CloudOSApplication()
    
    try:
        success = await app.start()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        app.logger.info("Received keyboard interrupt")
    except Exception as e:
        app.logger.critical(f"Unhandled exception: {str(e)}", exc_info=True)
        sys.exit(1)
    finally:
        await app.shutdown()


if __name__ == "__main__":
    # Check Python version
    if sys.version_info < (3, 9):
        print("CloudOS requires Python 3.9 or higher", file=sys.stderr)
        sys.exit(1)
    
    # Check if running as root (required for some system operations)
    if os.geteuid() != 0:
        print("Warning: CloudOS may require root privileges for full functionality", file=sys.stderr)
    
    # Run the application
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nCloudOS interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(1)