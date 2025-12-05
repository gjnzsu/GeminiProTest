"""
Test if proxy is working for Google Gemini API.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

def test_proxy():
    """Test proxy configuration."""
    print("=" * 70)
    print("Proxy Configuration Test")
    print("=" * 70)
    
    # Check environment variables
    http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
    https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
    
    print("\n📋 Current proxy settings:")
    if http_proxy:
        print(f"   HTTP_PROXY: {http_proxy}")
    else:
        print("   HTTP_PROXY: Not set")
    
    if https_proxy:
        print(f"   HTTPS_PROXY: {https_proxy}")
    else:
        print("   HTTPS_PROXY: Not set")
    
    # Check Windows proxy
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
        )
        proxy_enable = winreg.QueryValueEx(key, "ProxyEnable")[0]
        if proxy_enable:
            proxy_server = winreg.QueryValueEx(key, "ProxyServer")[0]
            print(f"\n   Windows proxy detected: {proxy_server}")
            
            if not https_proxy:
                print(f"\n💡 Suggestion: Add to your .env file:")
                print(f"   HTTPS_PROXY=http://{proxy_server}")
                print(f"   HTTP_PROXY=http://{proxy_server}")
        winreg.CloseKey(key)
    except Exception as e:
        print(f"\n   Could not read Windows proxy settings: {e}")
    
    # Test connection with proxy
    if https_proxy or http_proxy:
        print("\n🔍 Testing connection with proxy...")
        try:
            import urllib.request
            proxy_handler = urllib.request.ProxyHandler({
                'http': http_proxy or https_proxy,
                'https': https_proxy or http_proxy
            })
            opener = urllib.request.build_opener(proxy_handler)
            
            response = opener.open('https://generativelanguage.googleapis.com', timeout=10)
            print("   ✓ Connection successful with proxy!")
            return True
        except Exception as e:
            print(f"   ✗ Connection failed: {e}")
            return False
    else:
        print("\n⚠️  No proxy configured in environment variables")
        print("   If you have a proxy, add it to your .env file:")
        print("   HTTPS_PROXY=http://127.0.0.1:7897")
        return False


if __name__ == "__main__":
    success = test_proxy()
    if not success:
        print("\n" + "=" * 70)
        print("SOLUTIONS:")
        print("=" * 70)
        print("1. Add proxy to your .env file:")
        print("   HTTPS_PROXY=http://127.0.0.1:7897")
        print("   HTTP_PROXY=http://127.0.0.1:7897")
        print("\n2. Or set environment variables:")
        print("   $env:HTTPS_PROXY='http://127.0.0.1:7897'")
        print("   $env:HTTP_PROXY='http://127.0.0.1:7897'")
        print("\n3. Make sure your proxy/VPN is running and working")
        print("=" * 70)

