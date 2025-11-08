# opsec

DNS Blocker - A tool to stop DNS resolution on your system.

## ⚠️ WARNING

This tool will **break DNS resolution** on your system. Use it responsibly and only for legitimate testing, security research, or educational purposes.

## Features

- Blocks DNS resolution by modifying system DNS settings
- Supports Linux, macOS, and Windows
- Easy to enable and disable DNS blocking
- Automatic backup and restore functionality

## Usage

### Block DNS

To stop DNS from working:

```bash
sudo python3 dns_blocker.py block
```

This will:
- Modify system DNS settings to use invalid DNS servers (0.0.0.0)
- Make DNS resolution fail for all domains
- Backup original DNS configuration

### Unblock DNS

To restore DNS functionality:

```bash
sudo python3 dns_blocker.py unblock
```

This will restore your original DNS settings or set them to Google DNS (8.8.8.8) as a fallback.

## Requirements

- Python 3.x
- Administrator/root privileges (sudo)
- Supported OS: Linux, macOS, or Windows

## How It Works

The DNS blocker works by:
1. **Linux**: Modifying `/etc/resolv.conf` to point to an invalid nameserver (0.0.0.0)
2. **macOS**: Using `networksetup` to configure network interfaces with invalid DNS servers
3. **Windows**: Using `netsh` to set invalid DNS servers for network interfaces

When DNS is blocked, all DNS resolution attempts will fail, effectively stopping network services that rely on DNS from working.

## Safety

- Always run with appropriate permissions
- Backup DNS settings are automatically created
- Can be easily reversed with the `unblock` command
- Confirmation prompt before blocking to prevent accidents

## License

For educational and security testing purposes only. Use responsibly.