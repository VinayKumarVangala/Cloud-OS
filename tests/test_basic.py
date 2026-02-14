"""
Basic tests for CloudOS core functionality
"""

import pytest
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from utils import get_logger, get_config, CloudOSError, ErrorHandler
from core.system import SystemManager
from core.authentication import AuthenticationManager
from core.sync import SyncManager


class TestUtils:
    """Test utility modules"""
    
    def test_logger_creation(self):
        """Test logger creation"""
        logger = get_logger("test")
        assert logger is not None
        assert logger.name == "test"
    
    def test_config_manager(self):
        """Test configuration manager"""
        config = get_config()
        assert config is not None
        
        # Test default values
        assert config.get('log_level', 'INFO') == 'INFO'
        assert config.get('sync_interval', 30) == 30
    
    def test_error_handling(self):
        """Test error handling"""
        error = CloudOSError("Test error")
        assert error.message == "Test error"
        assert error.error_code is not None
        
        error_dict = error.to_dict()
        assert 'error_code' in error_dict
        assert 'message' in error_dict


class TestCoreModules:
    """Test core modules"""
    
    @pytest.mark.asyncio
    async def test_system_manager_init(self):
        """Test system manager initialization"""
        system_manager = SystemManager()
        await system_manager.initialize()
        
        system_info = system_manager.get_system_info()
        assert 'platform' in system_info
        assert 'cpu_count' in system_info
    
    @pytest.mark.asyncio
    async def test_auth_manager_init(self):
        """Test authentication manager initialization"""
        # This test will fail without proper OAuth config
        # but we can test the basic structure
        auth_manager = AuthenticationManager()
        
        # Test without authentication
        assert not auth_manager.is_authenticated()
        assert auth_manager.get_current_user() is None
    
    @pytest.mark.asyncio
    async def test_sync_manager_init(self):
        """Test sync manager initialization"""
        sync_manager = SyncManager()
        
        # Test sync status
        status = sync_manager.get_sync_status()
        assert 'active' in status
        assert 'queue_size' in status


class TestIntegration:
    """Integration tests"""
    
    @pytest.mark.asyncio
    async def test_basic_workflow(self):
        """Test basic CloudOS workflow"""
        # Initialize managers
        system_manager = SystemManager()
        auth_manager = AuthenticationManager()
        sync_manager = SyncManager()
        
        # Initialize system manager (should work without config)
        await system_manager.initialize()
        assert system_manager.get_system_info() is not None
        
        # Test health check
        health_ok = await system_manager.health_check()
        assert isinstance(health_ok, bool)
        
        # Test sync queue
        sync_manager.queue_sync("/test/file.txt", "upload")
        status = sync_manager.get_sync_status()
        assert status['queue_size'] == 1


if __name__ == "__main__":
    pytest.main([__file__])