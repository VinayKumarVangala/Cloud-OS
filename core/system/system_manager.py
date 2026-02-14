"""
CloudOS System Manager

Handles system-level operations, hardware monitoring, and system health checks.
"""

import asyncio
import psutil
from typing import Dict, Any, Optional
from pathlib import Path

from utils import get_logger, get_config, error_handler, ErrorCategory


class SystemManager:
    """System management and monitoring"""
    
    def __init__(self):
        self.logger = get_logger("cloudos.system")
        self.config = get_config()
        self.monitoring_active = False
        self._system_info: Optional[Dict[str, Any]] = None
    
    async def initialize(self):
        """Initialize system manager"""
        self.logger.info("Initializing system manager...")
        
        # Collect initial system information
        self._system_info = await self._collect_system_info()
        self.logger.info(f"System initialized: {self._system_info['platform']} "
                        f"with {self._system_info['cpu_count']} CPUs and "
                        f"{self._system_info['memory_total_gb']:.1f}GB RAM")
    
    @error_handler(category=ErrorCategory.SYSTEM)
    async def _collect_system_info(self) -> Dict[str, Any]:
        """Collect system information"""
        import platform
        
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            'platform': platform.platform(),
            'architecture': platform.architecture()[0],
            'processor': platform.processor(),
            'cpu_count': psutil.cpu_count(),
            'memory_total_gb': memory.total / (1024**3),
            'disk_total_gb': disk.total / (1024**3),
            'disk_free_gb': disk.free / (1024**3),
            'boot_time': psutil.boot_time()
        }
    
    async def start_monitoring(self):
        """Start system monitoring"""
        self.monitoring_active = True
        self.logger.info("Starting system monitoring...")
        
        while self.monitoring_active:
            try:
                # Monitor system resources every 30 seconds
                await asyncio.sleep(30)
                
                if self.monitoring_active:
                    await self._monitor_resources()
                    
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in system monitoring: {e}")
                await asyncio.sleep(5)  # Brief pause before retry
    
    @error_handler(category=ErrorCategory.SYSTEM)
    async def _monitor_resources(self):
        """Monitor system resources"""
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Memory usage
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        
        # Disk usage
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        
        # Log resource usage
        self.logger.debug(f"System resources: CPU {cpu_percent:.1f}%, "
                         f"Memory {memory_percent:.1f}%, Disk {disk_percent:.1f}%")
        
        # Alert on high resource usage
        if cpu_percent > 90:
            self.logger.warning(f"High CPU usage: {cpu_percent:.1f}%")
        
        if memory_percent > 90:
            self.logger.warning(f"High memory usage: {memory_percent:.1f}%")
        
        if disk_percent > 90:
            self.logger.warning(f"High disk usage: {disk_percent:.1f}%")
    
    async def health_check(self) -> bool:
        """Perform system health check"""
        try:
            # Check if critical processes are running
            # Check disk space
            disk = psutil.disk_usage('/')
            if disk.free < 1024**3:  # Less than 1GB free
                self.logger.warning("Low disk space detected")
                return False
            
            # Check memory
            memory = psutil.virtual_memory()
            if memory.percent > 95:
                self.logger.warning("Critical memory usage detected")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get current system information"""
        return self._system_info or {}
    
    async def shutdown(self):
        """Shutdown system manager"""
        self.logger.info("Shutting down system manager...")
        self.monitoring_active = False