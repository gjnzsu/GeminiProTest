"""
Test network connectivity to Google Gemini API.
"""

import socket
import sys
import urllib.request
import ssl

def test_connectivity():
    """Test various connectivity methods."""
    host = "generativelanguage.googleapis.com"
    port = 443
    
    print("=" * 70)
    print("Network Connectivity Test for Google Gemini API")
    print("=" * 70)
    
    # Test 1: DNS Resolution
    print("\n1. Testing DNS resolution...")
    try:
        ip = socket.gethostbyname(host)
        print(f"   ✓ DNS resolved: {host} -> {ip}")
    except socket.gaierror as e:
        print(f"   ✗ DNS resolution failed: {e}")
        print("   → Check your DNS settings or try using Google DNS (8.8.8.8)")
        return False
    
    # Test 2: TCP Connection
    print("\n2. Testing TCP connection...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        result = sock.connect_ex((host, port))
        sock.close()
        if result == 0:
            print(f"   ✓ TCP connection successful on port {port}")
        else:
            print(f"   ✗ TCP connection failed (error code: {result})")
            print("   → Check firewall settings or proxy configuration")
            return False
    except Exception as e:
        print(f"   ✗ TCP connection failed: {e}")
        print("   → Possible firewall or network restriction")
        return False
    
    # Test 3: HTTPS Connection
    print("\n3. Testing HTTPS connection...")
    try:
        context = ssl.create_default_context()
        with urllib.request.urlopen(
            f"https://{host}",
            timeout=10,
            context=context
        ) as response:
            print(f"   ✓ HTTPS connection successful")
            print(f"   Status: {response.status}")
    except urllib.error.URLError as e:
        print(f"   ✗ HTTPS connection failed: {e}")
        print("   → SSL/TLS or proxy issue")
        return False
    except Exception as e:
        print(f"   ✗ HTTPS connection failed: {e}")
        return False
    
    # Test 4: Check IPv6
    print("\n4. Testing IPv6 connectivity...")
    try:
        ipv6 = socket.getaddrinfo(host, port, socket.AF_INET6)
        print(f"   ⚠️  IPv6 addresses found: {len(ipv6)}")
        print("   → If IPv6 is causing issues, try disabling it")
    except Exception as e:
        print(f"   ℹ️  IPv6 not available or not causing issues")
    
    print("\n" + "=" * 70)
    print("✓ All connectivity tests passed!")
    print("=" * 70)
    return True


def check_proxy():
    """Check if proxy is configured."""
    print("\n5. Checking proxy configuration...")
    import os
    
    http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
    https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
    
    if http_proxy or https_proxy:
        print(f"   ⚠️  Proxy detected:")
        if http_proxy:
            print(f"      HTTP_PROXY: {http_proxy}")
        if https_proxy:
            print(f"      HTTPS_PROXY: {https_proxy}")
        print("   → Make sure proxy is working correctly")
    else:
        print("   ℹ️  No proxy configured")
    
    # Check Windows proxy settings
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
        )
        proxy_enable = winreg.QueryValueEx(key, "ProxyEnable")[0]
        if proxy_enable:
            proxy_server = winreg.QueryValueEx(key, "ProxyServer")[0]
            print(f"   ⚠️  Windows proxy enabled: {proxy_server}")
        else:
            print("   ℹ️  Windows proxy disabled")
        winreg.CloseKey(key)
    except Exception:
        pass


if __name__ == "__main__":
    check_proxy()
    success = test_connectivity()
    
    if not success:
        print("\n" + "=" * 70)
        print("TROUBLESHOOTING SUGGESTIONS:")
        print("=" * 70)
        print("1. Check if you're behind a corporate firewall/proxy")
        print("2. Try disabling IPv6:")
        print("   netsh interface ipv6 set global randomizeidentifiers=disabled")
        print("3. Try using Google DNS:")
        print("   Primary: 8.8.8.8, Secondary: 8.8.4.4")
        print("4. Check if VPN is blocking connections")
        print("5. Try from a different network (mobile hotspot)")
        print("6. Contact your network administrator")
        print("=" * 70)

