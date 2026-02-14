"""
CloudOS Configuration Manager

Handles environment variables, configuration files, and settings management
for all CloudOS components with validation and type conversion.
"""

import os
import json
from typing import Any, Dict, Optional, Union, Type, List
from pathlib import Path
from dataclasses import dataclass, field

# Optional imports with fallbacks
try:
    import yaml
except ImportError:
    yaml = None

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

from .error_handler import ConfigurationError


@dataclass
class CloudOSConfig:
    """CloudOS configuration data class"""
    
    # Authentication
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8080/auth/callback"
    microsoft_client_id: str = ""
    microsoft_client_secret: str = ""
    microsoft_redirect_uri: str = "http://localhost:8080/auth/microsoft/callback"
    dropbox_app_key: str = ""
    dropbox_app_secret: str = ""
    
    # Encryption
    master_encryption_key: str = ""
    encryption_salt: str = ""
    db_encryption_key: str = ""
    
    # Database
    database_path: str = "/opt/cloudos/data/cloudos.db"
    
    # Logging
    log_level: str = "INFO"
    log_file_path: str = "/var/log/cloudos/cloudos.log"
    max_log_size: int = 100
    log_backup_count: int = 5
    
    # Sync Configuration
    sync_interval: int = 30
    max_concurrent_syncs: int = 5
    bandwidth_limit: int = 0
    conflict_resolution: str = "auto"
    
    # Security
    session_timeout: int = 480
    max_login_attempts: int = 5
    lockout_duration: int = 30
    enable_2fa: bool = True
    
    # Web Filtering
    enable_web_filter: bool = True
    default_filter_policy: str = "allow"
    filter_dns_primary: str = "1.1.1.1"
    filter_dns_secondary: str = "8.8.8.8"
    
    # System
    cloudos_version: str = "1.0.0"
    system_locale: str = "en_US.UTF-8"
    system_timezone: str = "UTC"
    debug_mode: bool = False
    
    # Cloud Storage
    default_cloud_provider: str = "google_drive"
    enable_multi_cloud_backup: bool = True
    cloud_sync_timeout: int = 300
    
    # Network
    enable_vpn: bool = False
    vpn_config_path: str = "/etc/cloudos/vpn/"
    firewall_rules_path: str = "/etc/cloudos/firewall/rules.json"
    
    # Development
    dev_mode: bool = False
    dev_api_base_url: str = "http://localhost:8000"
    dev_skip_auth: bool = False
    
    # Additional configuration paths
    config_paths: List[str] = field(default_factory=lambda: [
        "/etc/cloudos/config.yaml",
        "~/.cloudos/config.yaml",
        "./config.yaml"
    ])


class ConfigManager:
    """Configuration manager for CloudOS"""
    
    def __init__(self, config_file: Optional[str] = None, env_file: Optional[str] = None):
        self.config_file = config_file
        self.env_file = env_file or ".env"
        self._config: Optional[CloudOSConfig] = None
        self._env_loaded = False
        self._load_configuration()
    
    def _load_configuration(self):
        """Load configuration from environment and files"""
        # Load environment variables
        self._load_env_file()
        
        # Create base configuration from environment
        self._config = self._create_config_from_env()
        
        # Override with configuration file if specified
        if self.config_file:
            self._load_config_file(self.config_file)
        else:
            # Try default config file locations
            self._load_default_config_files()
    
    def _load_env_file(self):
        """Load environment variables from .env file"""
        if not self._env_loaded and os.path.exists(self.env_file):
            if load_dotenv:
                load_dotenv(self.env_file)
            else:
                # Manual .env loading if dotenv not available
                self._load_env_manual(self.env_file)
            self._env_loaded = True
    
    def _load_env_manual(self, env_file: str):
        """Manually load .env file without dotenv"""
        try:
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
        except Exception:
            pass  # Ignore errors in manual loading
    
    def _create_config_from_env(self) -> CloudOSConfig:
        """Create configuration object from environment variables"""
        config_data = {}
        
        # Map environment variables to config fields
        env_mapping = {
            'GOOGLE_CLIENT_ID': 'google_client_id',
            'GOOGLE_CLIENT_SECRET': 'google_client_secret',
            'GOOGLE_REDIRECT_URI': 'google_redirect_uri',
            'MICROSOFT_CLIENT_ID': 'microsoft_client_id',
            'MICROSOFT_CLIENT_SECRET': 'microsoft_client_secret',
            'MICROSOFT_REDIRECT_URI': 'microsoft_redirect_uri',
            'DROPBOX_APP_KEY': 'dropbox_app_key',
            'DROPBOX_APP_SECRET': 'dropbox_app_secret',
            'MASTER_ENCRYPTION_KEY': 'master_encryption_key',
            'ENCRYPTION_SALT': 'encryption_salt',
            'DB_ENCRYPTION_KEY': 'db_encryption_key',
            'DATABASE_PATH': 'database_path',
            'LOG_LEVEL': 'log_level',
            'LOG_FILE_PATH': 'log_file_path',
            'MAX_LOG_SIZE': 'max_log_size',
            'LOG_BACKUP_COUNT': 'log_backup_count',
            'SYNC_INTERVAL': 'sync_interval',
            'MAX_CONCURRENT_SYNCS': 'max_concurrent_syncs',
            'BANDWIDTH_LIMIT': 'bandwidth_limit',
            'CONFLICT_RESOLUTION': 'conflict_resolution',
            'SESSION_TIMEOUT': 'session_timeout',
            'MAX_LOGIN_ATTEMPTS': 'max_login_attempts',
            'LOCKOUT_DURATION': 'lockout_duration',
            'ENABLE_2FA': 'enable_2fa',
            'ENABLE_WEB_FILTER': 'enable_web_filter',
            'DEFAULT_FILTER_POLICY': 'default_filter_policy',
            'FILTER_DNS_PRIMARY': 'filter_dns_primary',
            'FILTER_DNS_SECONDARY': 'filter_dns_secondary',
            'CLOUDOS_VERSION': 'cloudos_version',
            'SYSTEM_LOCALE': 'system_locale',
            'SYSTEM_TIMEZONE': 'system_timezone',
            'DEBUG_MODE': 'debug_mode',
            'DEFAULT_CLOUD_PROVIDER': 'default_cloud_provider',
            'ENABLE_MULTI_CLOUD_BACKUP': 'enable_multi_cloud_backup',
            'CLOUD_SYNC_TIMEOUT': 'cloud_sync_timeout',
            'ENABLE_VPN': 'enable_vpn',
            'VPN_CONFIG_PATH': 'vpn_config_path',
            'FIREWALL_RULES_PATH': 'firewall_rules_path',
            'DEV_MODE': 'dev_mode',
            'DEV_API_BASE_URL': 'dev_api_base_url',
            'DEV_SKIP_AUTH': 'dev_skip_auth'
        }
        
        for env_var, config_key in env_mapping.items():
            value = os.getenv(env_var)
            if value is not None:
                config_data[config_key] = self._convert_value(value, config_key)
        
        return CloudOSConfig(**config_data)
    
    def _convert_value(self, value: str, key: str) -> Any:
        """Convert string value to appropriate type based on config key"""
        # Boolean fields
        bool_fields = {
            'enable_2fa', 'enable_web_filter', 'debug_mode', 
            'enable_multi_cloud_backup', 'enable_vpn', 'dev_mode', 'dev_skip_auth'
        }
        
        # Integer fields
        int_fields = {
            'max_log_size', 'log_backup_count', 'sync_interval', 
            'max_concurrent_syncs', 'bandwidth_limit', 'session_timeout',
            'max_login_attempts', 'lockout_duration', 'cloud_sync_timeout'
        }
        
        if key in bool_fields:
            return value.lower() in ('true', '1', 'yes', 'on')
        elif key in int_fields:
            try:
                return int(value)
            except ValueError:
                raise ConfigurationError(f"Invalid integer value for {key}: {value}")
        else:
            return value
    
    def _load_config_file(self, config_path: str):
        """Load configuration from YAML or JSON file"""
        path = Path(config_path).expanduser()
        
        if not path.exists():
            raise ConfigurationError(f"Configuration file not found: {config_path}")
        
        try:
            with open(path, 'r') as f:
                if path.suffix.lower() in ['.yaml', '.yml']:
                    if yaml:
                        file_config = yaml.safe_load(f)
                    else:
                        raise ConfigurationError("YAML support not available - install pyyaml")
                elif path.suffix.lower() == '.json':
                    file_config = json.load(f)
                else:
                    raise ConfigurationError(f"Unsupported config file format: {path.suffix}")
            
            # Update configuration with file values
            if file_config:
                self._update_config_from_dict(file_config)
                
        except Exception as e:
            raise ConfigurationError(f"Error loading config file {config_path}: {str(e)}")
    
    def _load_default_config_files(self):
        """Load configuration from default locations"""
        for config_path in self._config.config_paths:
            path = Path(config_path).expanduser()
            if path.exists():
                try:
                    self._load_config_file(str(path))
                    break  # Use first found config file
                except ConfigurationError:
                    continue  # Try next config file
    
    def _update_config_from_dict(self, config_dict: Dict[str, Any]):
        """Update configuration from dictionary"""
        for key, value in config_dict.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        if self._config is None:
            return default
        
        return getattr(self._config, key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        if self._config is None:
            self._config = CloudOSConfig()
        
        if hasattr(self._config, key):
            setattr(self._config, key, value)
        else:
            raise ConfigurationError(f"Unknown configuration key: {key}")
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration as dictionary"""
        if self._config is None:
            return {}
        
        return {
            field.name: getattr(self._config, field.name)
            for field in self._config.__dataclass_fields__.values()
        }
    
    def validate_required_config(self) -> List[str]:
        """Validate required configuration and return missing keys"""
        required_keys = [
            'google_client_id', 'google_client_secret',
            'master_encryption_key', 'encryption_salt'
        ]
        
        missing_keys = []
        for key in required_keys:
            if not self.get(key):
                missing_keys.append(key)
        
        return missing_keys
    
    def save_config(self, config_path: str):
        """Save current configuration to file"""
        path = Path(config_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        
        config_dict = self.get_all()
        
        try:
            with open(path, 'w') as f:
                if path.suffix.lower() in ['.yaml', '.yml']:
                    if yaml:
                        yaml.dump(config_dict, f, default_flow_style=False)
                    else:
                        raise ConfigurationError("YAML support not available - install pyyaml")
                elif path.suffix.lower() == '.json':
                    json.dump(config_dict, f, indent=2)
                else:
                    raise ConfigurationError(f"Unsupported config file format: {path.suffix}")
        except Exception as e:
            raise ConfigurationError(f"Error saving config file {config_path}: {str(e)}")
    
    def reload(self):
        """Reload configuration from sources"""
        self._env_loaded = False
        self._load_configuration()


# Global configuration manager instance
_config_manager: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """Get global configuration manager instance"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def init_config(config_file: Optional[str] = None, env_file: Optional[str] = None) -> ConfigManager:
    """Initialize global configuration manager"""
    global _config_manager
    _config_manager = ConfigManager(config_file, env_file)
    return _config_manager