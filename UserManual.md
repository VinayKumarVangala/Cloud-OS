# CloudOS User Manual

**Version**: 1.0.0-dev  
**Last Updated**: December 2024

## 📋 System Requirements

### Minimum Requirements
- **CPU**: x86_64 architecture, 2+ cores
- **RAM**: 2GB minimum, 4GB recommended
- **Storage**: 8GB USB drive minimum, 16GB recommended
- **Network**: WiFi or Ethernet connectivity
- **Graphics**: Intel, AMD, or NVIDIA (open source drivers)

### Supported Hardware
- **Boot Methods**: USB, CD/DVD, network boot (PXE)
- **File Systems**: ext4, NTFS, FAT32
- **Network**: 802.11 WiFi, Gigabit Ethernet
- **Security**: TPM 2.0, hardware security keys

## 🚀 Installation & Setup

### Step 1: Download CloudOS
```bash
git clone https://github.com/cloudos/cloudos.git
cd cloudos
```

### Step 2: Install Dependencies
```bash
# Run automated setup
python scripts/setup.py

# Or manual installation
pip install -r requirements.txt
```

### Step 3: Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit configuration file
nano .env
```

### Step 4: Required Configuration
Edit `.env` file with your credentials:

```bash
# Google OAuth (Required)
GOOGLE_CLIENT_ID=your_google_client_id_here
GOOGLE_CLIENT_SECRET=your_google_client_secret_here

# Encryption (Required)
MASTER_ENCRYPTION_KEY=your_32_byte_hex_key_here
ENCRYPTION_SALT=your_16_byte_hex_salt_here
```

### Step 5: Generate Encryption Keys
```bash
# Generate master encryption key
openssl rand -hex 32

# Generate encryption salt
openssl rand -hex 16
```

## 🔧 Configuration

### Environment Variables (.env)

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `GOOGLE_CLIENT_ID` | Yes | Google OAuth client ID | - |
| `GOOGLE_CLIENT_SECRET` | Yes | Google OAuth secret | - |
| `MASTER_ENCRYPTION_KEY` | Yes | 32-byte hex encryption key | - |
| `LOG_LEVEL` | No | Logging level | INFO |
| `SYNC_INTERVAL` | No | Sync interval in seconds | 30 |
| `SESSION_TIMEOUT` | No | Session timeout in minutes | 480 |

### Configuration Files

#### System-wide Configuration
```bash
/etc/cloudos/config.yaml
```

#### User-specific Configuration
```bash
~/.cloudos/config.yaml
```

#### Development Configuration
```bash
./config.yaml
```

## 🎮 Usage

### Starting CloudOS
```bash
# Start CloudOS
python main.py

# Start with custom config
python main.py --config /path/to/config.yaml
```

### Command Line Interface
```bash
# Check system status
python cli.py status

# Run system tests
python cli.py test

# Test authentication
python cli.py auth --provider google

# Queue file for sync
python cli.py sync /path/to/file.txt

# Check configuration
python cli.py config-check

# View recent logs
python cli.py logs
```

### Authentication Process
1. **Start CloudOS** → System launches authentication
2. **Choose Provider** → Select Google, Microsoft, or Dropbox
3. **Browser Login** → Complete OAuth in browser
4. **Grant Permissions** → Allow CloudOS access to files
5. **Session Active** → Return to CloudOS with authenticated session

### File Synchronization
1. **Automatic Sync** → Files sync every 30 seconds by default
2. **Manual Sync** → Use CLI or UI to force immediate sync
3. **Conflict Resolution** → System handles conflicts automatically
4. **Status Monitoring** → Check sync status in real-time

## 🔍 Troubleshooting

### Common Issues

#### Authentication Failed
**Problem**: OAuth authentication fails
**Solution**:
1. Verify `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in `.env`
2. Check internet connectivity
3. Ensure OAuth redirect URI is configured correctly
4. Try: `python cli.py auth --provider google`

#### Sync Not Working
**Problem**: Files not synchronizing
**Solution**:
1. Check authentication status: `python cli.py status`
2. Verify cloud provider credentials
3. Check network connectivity
4. Review logs: `python cli.py logs`

#### High Memory Usage
**Problem**: System using too much RAM
**Solution**:
1. Reduce `MAX_CONCURRENT_SYNCS` in configuration
2. Lower `SYNC_INTERVAL` to reduce frequency
3. Check for large files in sync queue
4. Monitor: `python cli.py status`

#### Configuration Errors
**Problem**: Missing or invalid configuration
**Solution**:
1. Run: `python cli.py config-check`
2. Copy fresh template: `cp .env.example .env`
3. Regenerate encryption keys
4. Validate YAML syntax in config files

### Log Files

#### Default Log Locations
- **Main Log**: `/var/log/cloudos/cloudos.log`
- **Error Log**: `/var/log/cloudos/cloudos_error.log`
- **Development**: `./logs/cloudos.log`

#### Log Levels
- **DEBUG**: Detailed debugging information
- **INFO**: General information messages
- **WARNING**: Warning messages
- **ERROR**: Error conditions
- **CRITICAL**: Critical error conditions

## 🔒 Security

### Encryption
- All data encrypted with AES-256
- Master key stored securely
- Per-file encryption keys derived from master key

### Authentication
- OAuth 2.0 with major cloud providers
- Session timeout configurable
- Multi-factor authentication support

### Network Security
- All communications use TLS 1.3+
- Optional VPN integration
- Configurable firewall rules

## 📊 Performance Optimization

### Sync Performance
```bash
# Reduce sync interval for faster updates
SYNC_INTERVAL=10

# Increase concurrent syncs for better throughput
MAX_CONCURRENT_SYNCS=10

# Set bandwidth limits
BANDWIDTH_LIMIT=1000  # KB/s
```

### Memory Optimization
```bash
# Reduce log file size
MAX_LOG_SIZE=50  # MB

# Limit backup log files
LOG_BACKUP_COUNT=3
```

### Storage Optimization
```bash
# Enable compression
ENABLE_COMPRESSION=true

# Set cache limits
MAX_CACHE_SIZE=1000  # MB
```

## ❓ Frequently Asked Questions

### Q: Can I use multiple cloud providers simultaneously?
**A**: Yes, CloudOS supports multi-cloud backup. Set `ENABLE_MULTI_CLOUD_BACKUP=true` in configuration.

### Q: How do I create a bootable USB?
**A**: USB creation tools are planned for Phase 4. Currently, CloudOS runs as a desktop application.

### Q: Is my data secure?
**A**: Yes, all data is encrypted with AES-256. CloudOS never stores your cloud credentials - it uses OAuth tokens.

### Q: Can I work offline?
**A**: Yes, CloudOS caches frequently accessed files for offline use. Changes sync when connectivity returns.

### Q: How do I backup my configuration?
**A**: Copy your `.env` file and any custom YAML configuration files to a secure location.

### Q: What happens if I lose my encryption key?
**A**: Encrypted data cannot be recovered without the master encryption key. Store it securely.

### Q: Can I contribute to CloudOS development?
**A**: Yes! See the Contributing section in README.md for guidelines.

### Q: How do I report bugs?
**A**: Create an issue on GitHub with logs and steps to reproduce the problem.

## 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Email**: support@cloudos.dev

---

**Need Help?** Run `python cli.py --help` for command-line assistance.