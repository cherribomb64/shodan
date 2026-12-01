#!/usr/bin/env python3
"""
Quick fingerprint script for Shodan-discovered hosts.
Takes an IP, grabs banners from common ports, suggests what it might be.
"""

import sys
import socket
import ssl

PORTS = [22, 23, 80, 443, 445, 502, 1883, 2375, 3389, 554, 5900, 6379, 7547, 8000, 8080, 9100, 10001]

def grab_banner(ip, port, timeout=5):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((ip, port))
        
        if port == 443:
            context = ssl._create_unverified_context()
            sock = context.wrap_socket(sock, server_hostname=ip)
        
        sock.send(b'\r\n')
        banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
        sock.close()
        return banner
    except Exception as e:
        return str(e)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <ip>")
        sys.exit(1)
    
    target = sys.argv[1]
    print(f"[*] Fingerprinting {target}...\n")
    
    for port in PORTS:
        banner = grab_banner(target, port)
        if "refused" not in banner and "timeout" not in banner:
            print(f"[+] Port {port}: {banner[:100]}")
