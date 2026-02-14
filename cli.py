#!/usr/bin/env python3
"""
CloudOS Command Line Interface

Provides command-line tools for CloudOS management, configuration, and testing.
"""

import sys
import asyncio
import click
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils import get_logger, get_config, init_config
from core.system import SystemManager
from core.authentication import AuthenticationManager
from core.sync import SyncManager


@click.group()
@click.option('--config', '-c', help='Configuration file path')
@click.option('--env-file', '-e', help='Environment file path')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def cli(config, env_file, verbose):
    """CloudOS Command Line Interface"""
    # Initialize configuration
    if config or env_file:
        init_config(config, env_file)
    
    if verbose:
        click.echo("CloudOS CLI - Verbose mode enabled")


@cli.command()
def status():
    """Show CloudOS system status"""
    click.echo("CloudOS System Status")
    click.echo("=" * 30)
    
    try:
        config = get_config()
        
        # Show configuration status
        click.echo(f"Version: {config.get('cloudos_version', 'Unknown')}")
        click.echo(f"Debug Mode: {config.get('debug_mode', False)}")
        click.echo(f"Log Level: {config.get('log_level', 'INFO')}")
        
        # Validate configuration
        missing_keys = config.validate_required_config()
        if missing_keys:
            click.echo(f"⚠️  Missing configuration: {', '.join(missing_keys)}")
        else:
            click.echo("✅ Configuration is valid")
            
    except Exception as e:
        click.echo(f"❌ Error checking status: {e}")


@cli.command()
def test():
    """Run basic system tests"""
    click.echo("Running CloudOS system tests...")
    
    async def run_tests():
        try:
            # Test system manager
            click.echo("Testing system manager...")
            system_manager = SystemManager()
            await system_manager.initialize()
            
            system_info = system_manager.get_system_info()
            click.echo(f"✅ System: {system_info.get('platform', 'Unknown')}")
            
            # Test health check
            health_ok = await system_manager.health_check()
            click.echo(f"✅ Health check: {'OK' if health_ok else 'Failed'}")
            
            # Test authentication manager
            click.echo("Testing authentication manager...")
            auth_manager = AuthenticationManager()
            
            config = get_config()
            if config.get('dev_mode') and config.get('dev_skip_auth'):
                await auth_manager.initialize()
                auth_result = await auth_manager.authenticate_user()
                click.echo(f"✅ Authentication: {'OK' if auth_result else 'Failed'}")
            else:
                click.echo("⚠️  Authentication test skipped (requires dev mode)")
            
            # Test sync manager
            click.echo("Testing sync manager...")
            sync_manager = SyncManager()
            await sync_manager.initialize()
            
            sync_manager.queue_sync("/test/file.txt", "upload")
            status = sync_manager.get_sync_status()
            click.echo(f"✅ Sync queue: {status['queue_size']} items")
            
            click.echo("\n✅ All tests completed successfully!")
            
        except Exception as e:
            click.echo(f"❌ Test failed: {e}")
            return False
        
        return True
    
    # Run async tests
    success = asyncio.run(run_tests())
    if not success:
        sys.exit(1)


@cli.command()
@click.option('--provider', default='google', help='Authentication provider')
def auth(provider):
    """Test authentication with cloud provider"""
    click.echo(f"Testing authentication with {provider}...")
    
    async def test_auth():
        try:
            auth_manager = AuthenticationManager()
            await auth_manager.initialize()
            
            result = await auth_manager.authenticate_user(provider)
            if result:
                user = auth_manager.get_current_user()
                click.echo(f"✅ Authenticated as: {user.get('email', 'Unknown')}")
            else:
                click.echo("❌ Authentication failed")
                
        except Exception as e:
            click.echo(f"❌ Authentication error: {e}")
    
    asyncio.run(test_auth())


@cli.command()
@click.argument('file_path')
@click.option('--provider', help='Cloud provider')
def sync(file_path, provider):
    """Queue file for synchronization"""
    click.echo(f"Queuing {file_path} for sync...")
    
    async def test_sync():
        try:
            sync_manager = SyncManager()
            await sync_manager.initialize()
            
            sync_manager.queue_sync(file_path, "upload", provider)
            
            # Force immediate sync
            await sync_manager.force_sync(file_path)
            
            click.echo("✅ Sync completed")
            
        except Exception as e:
            click.echo(f"❌ Sync error: {e}")
    
    asyncio.run(test_sync())


@cli.command()
def config_check():
    """Check and validate configuration"""
    click.echo("CloudOS Configuration Check")
    click.echo("=" * 35)
    
    try:
        config = get_config()
        
        # Show all configuration
        all_config = config.get_all()
        
        for key, value in all_config.items():
            # Hide sensitive values
            if 'secret' in key.lower() or 'key' in key.lower():
                display_value = "***" if value else "Not set"
            else:
                display_value = value
            
            click.echo(f"{key}: {display_value}")
        
        # Validate required configuration
        missing_keys = config.validate_required_config()
        if missing_keys:
            click.echo(f"\n⚠️  Missing required configuration:")
            for key in missing_keys:
                click.echo(f"  - {key}")
        else:
            click.echo("\n✅ All required configuration is present")
            
    except Exception as e:
        click.echo(f"❌ Configuration error: {e}")


@cli.command()
def logs():
    """Show recent CloudOS logs"""
    config = get_config()
    log_file = Path(config.get('log_file_path', './logs/cloudos.log'))
    
    if log_file.exists():
        click.echo(f"Recent logs from {log_file}:")
        click.echo("=" * 50)
        
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
                # Show last 20 lines
                for line in lines[-20:]:
                    click.echo(line.rstrip())
        except Exception as e:
            click.echo(f"❌ Error reading log file: {e}")
    else:
        click.echo(f"Log file not found: {log_file}")


if __name__ == '__main__':
    cli()