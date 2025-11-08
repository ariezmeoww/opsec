#!/usr/bin/env python3
"""
DNS Blocker - A tool to stop DNS resolution

WARNING: This tool will break DNS resolution on your system.
Use with caution and only for legitimate testing/security purposes.
"""

import os
import sys
import platform
import subprocess
from pathlib import Path


class DNSBlocker:
    """Blocks DNS resolution by modifying system DNS settings"""
    
    def __init__(self):
        self.system = platform.system()
        self.hosts_file = self._get_hosts_file()
        self.backup_file = None
        
    def _get_hosts_file(self):
        """Get the path to the system hosts file"""
        if self.system == "Windows":
            return Path("C:/Windows/System32/drivers/etc/hosts")
        else:  # Linux, macOS, etc.
            return Path("/etc/hosts")
    
    def block_dns(self):
        """
        Block DNS by redirecting all DNS queries to invalid addresses
        This makes DNS resolution fail for all domains
        """
        if not self._check_permissions():
            print("ERROR: Insufficient permissions. Run with sudo/administrator privileges.")
            return False
        
        print(f"[*] Blocking DNS on {self.system}...")
        
        if self.system == "Linux":
            self._block_dns_linux()
        elif self.system == "Darwin":  # macOS
            self._block_dns_macos()
        elif self.system == "Windows":
            self._block_dns_windows()
        else:
            print(f"ERROR: Unsupported system: {self.system}")
            return False
        
        print("[+] DNS has been blocked successfully!")
        print("[!] DNS resolution will not work until unblocked")
        return True
    
    def _block_dns_linux(self):
        """Block DNS on Linux systems"""
        # Backup original resolv.conf
        try:
            subprocess.run(["cp", "/etc/resolv.conf", "/etc/resolv.conf.backup"], 
                         check=True, capture_output=True)
        except subprocess.CalledProcessError:
            pass
        
        # Write invalid nameserver to resolv.conf
        invalid_dns = "nameserver 0.0.0.0\n"
        try:
            with open("/etc/resolv.conf", "w") as f:
                f.write(invalid_dns)
            print("[+] /etc/resolv.conf modified to use invalid DNS server (0.0.0.0)")
        except PermissionError:
            print("ERROR: Permission denied writing to /etc/resolv.conf")
    
    def _block_dns_macos(self):
        """Block DNS on macOS"""
        try:
            # Get list of network services
            result = subprocess.run(
                ["networksetup", "-listallnetworkservices"],
                capture_output=True, text=True, check=True
            )
            
            services = [line.strip() for line in result.stdout.split('\n')[1:] if line.strip()]
            
            # Set invalid DNS for each service
            for service in services:
                if not service.startswith('*'):
                    try:
                        subprocess.run(
                            ["networksetup", "-setdnsservers", service, "0.0.0.0"],
                            check=True, capture_output=True
                        )
                        print(f"[+] Set invalid DNS for service: {service}")
                    except subprocess.CalledProcessError:
                        pass
        except Exception as e:
            print(f"ERROR: Failed to block DNS on macOS: {e}")
    
    def _block_dns_windows(self):
        """Block DNS on Windows"""
        try:
            # Use netsh to set invalid DNS server
            subprocess.run(
                ['netsh', 'interface', 'ip', 'set', 'dns', 'name="Ethernet"', 
                 'static', '0.0.0.0'],
                check=True, capture_output=True
            )
            print("[+] Set invalid DNS server for Ethernet interface")
            
            # Also try for Wi-Fi
            try:
                subprocess.run(
                    ['netsh', 'interface', 'ip', 'set', 'dns', 'name="Wi-Fi"', 
                     'static', '0.0.0.0'],
                    capture_output=True
                )
                print("[+] Set invalid DNS server for Wi-Fi interface")
            except:
                pass
        except Exception as e:
            print(f"ERROR: Failed to block DNS on Windows: {e}")
    
    def unblock_dns(self):
        """Restore DNS functionality"""
        if not self._check_permissions():
            print("ERROR: Insufficient permissions. Run with sudo/administrator privileges.")
            return False
        
        print(f"[*] Unblocking DNS on {self.system}...")
        
        if self.system == "Linux":
            self._unblock_dns_linux()
        elif self.system == "Darwin":
            self._unblock_dns_macos()
        elif self.system == "Windows":
            self._unblock_dns_windows()
        
        print("[+] DNS has been unblocked!")
        return True
    
    def _unblock_dns_linux(self):
        """Restore DNS on Linux"""
        try:
            if os.path.exists("/etc/resolv.conf.backup"):
                subprocess.run(["cp", "/etc/resolv.conf.backup", "/etc/resolv.conf"],
                             check=True, capture_output=True)
                subprocess.run(["rm", "/etc/resolv.conf.backup"],
                             check=True, capture_output=True)
                print("[+] Restored /etc/resolv.conf from backup")
            else:
                # Use common DNS servers as fallback
                with open("/etc/resolv.conf", "w") as f:
                    f.write("nameserver 8.8.8.8\nnameserver 8.8.4.4\n")
                print("[+] Set DNS to Google DNS (8.8.8.8, 8.8.4.4)")
        except Exception as e:
            print(f"ERROR: Failed to restore DNS: {e}")
    
    def _unblock_dns_macos(self):
        """Restore DNS on macOS"""
        try:
            result = subprocess.run(
                ["networksetup", "-listallnetworkservices"],
                capture_output=True, text=True, check=True
            )
            
            services = [line.strip() for line in result.stdout.split('\n')[1:] if line.strip()]
            
            for service in services:
                if not service.startswith('*'):
                    try:
                        subprocess.run(
                            ["networksetup", "-setdnsservers", service, "empty"],
                            check=True, capture_output=True
                        )
                        print(f"[+] Restored DNS for service: {service}")
                    except subprocess.CalledProcessError:
                        pass
        except Exception as e:
            print(f"ERROR: Failed to restore DNS on macOS: {e}")
    
    def _unblock_dns_windows(self):
        """Restore DNS on Windows"""
        try:
            subprocess.run(
                ['netsh', 'interface', 'ip', 'set', 'dns', 'name="Ethernet"', 'dhcp'],
                capture_output=True
            )
            print("[+] Restored DHCP DNS for Ethernet")
            
            try:
                subprocess.run(
                    ['netsh', 'interface', 'ip', 'set', 'dns', 'name="Wi-Fi"', 'dhcp'],
                    capture_output=True
                )
                print("[+] Restored DHCP DNS for Wi-Fi")
            except:
                pass
        except Exception as e:
            print(f"ERROR: Failed to restore DNS on Windows: {e}")
    
    def _check_permissions(self):
        """Check if script has necessary permissions"""
        if self.system in ["Linux", "Darwin"]:
            return os.geteuid() == 0
        elif self.system == "Windows":
            try:
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin() != 0
            except:
                return True  # Assume admin on Windows if check fails
        return True


def print_usage():
    """Print usage information"""
    print("""
DNS Blocker - Stop DNS resolution on your system

Usage:
    sudo python3 dns_blocker.py block    # Block DNS resolution
    sudo python3 dns_blocker.py unblock  # Restore DNS resolution
    
WARNING: This tool will break DNS resolution. Use responsibly!
""")


def main():
    """Main entry point"""
    if len(sys.argv) != 2 or sys.argv[1] not in ["block", "unblock"]:
        print_usage()
        sys.exit(1)
    
    blocker = DNSBlocker()
    
    if sys.argv[1] == "block":
        print("""
╔══════════════════════════════════════════════════════════════╗
║                      ⚠️  WARNING ⚠️                           ║
║                                                              ║
║  This will BLOCK DNS resolution on your system!             ║
║  Network connectivity requiring DNS will stop working.      ║
║                                                              ║
║  Use this tool responsibly and only for testing purposes.   ║
╚══════════════════════════════════════════════════════════════╝
        """)
        
        if input("Continue? (yes/no): ").lower() != "yes":
            print("Aborted.")
            sys.exit(0)
        
        blocker.block_dns()
    
    elif sys.argv[1] == "unblock":
        blocker.unblock_dns()


if __name__ == "__main__":
    main()
