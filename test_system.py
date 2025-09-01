#!/usr/bin/env python3
"""
Simple test script to verify FileBuddy system functionality
"""

import requests
import time
import json
import os
from pathlib import Path

API_BASE = "http://localhost:8000"

def test_health():
    """Test system health"""
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_upload():
    """Test file upload"""
    try:
        # Create a test file
        test_content = """
        This is a test document for FileBuddy.
        It contains some sample text to test the AI classification system.
        This document should be categorized as a test file.
        """
        
        test_file_path = "test_upload.txt"
        with open(test_file_path, "w") as f:
            f.write(test_content)
        
        # Upload the file
        with open(test_file_path, "rb") as f:
            files = {"files": f}
            data = {"priority": 1}
            response = requests.post(f"{API_BASE}/files/upload", files=files, data=data)
        
        # Clean up
        os.remove(test_file_path)
        
        if response.status_code == 200:
            print("✅ File upload test passed")
            return response.json()
        else:
            print(f"❌ File upload failed: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Upload test error: {e}")
        return None

def test_file_list():
    """Test file listing"""
    try:
        response = requests.get(f"{API_BASE}/files/list", timeout=10)
        if response.status_code == 200:
            files = response.json()
            print(f"✅ File list test passed ({len(files)} files)")
            return files
        else:
            print(f"❌ File list failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ File list error: {e}")
        return None

def test_stats():
    """Test statistics endpoint"""
    try:
        response = requests.get(f"{API_BASE}/stats", timeout=5)
        if response.status_code == 200:
            stats = response.json()
            print("✅ Statistics test passed")
            print(f"   Total files: {stats.get('files', {}).get('total_files', 0)}")
            print(f"   Queue size: {stats.get('queue', {}).get('total_pending', 0)}")
            return stats
        else:
            print(f"❌ Statistics failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Statistics error: {e}")
        return None

def main():
    """Run all tests"""
    print("🧪 Testing FileBuddy System")
    print("=" * 40)
    
    # Test health
    if not test_health():
        print("\n❌ System is not healthy. Please check Docker containers.")
        return False
    
    # Test stats
    test_stats()
    
    # Test file list
    test_file_list()
    
    # Test upload (optional - requires OpenAI key)
    print("\n📤 Testing file upload...")
    upload_result = test_upload()
    
    if upload_result:
        print("⏳ Waiting for processing...")
        time.sleep(5)
        
        # Check if file was processed
        files = test_file_list()
        if files:
            test_file = next((f for f in files if "test_upload" in f.get("OriginalName", "")), None)
            if test_file:
                print(f"✅ File processed: {test_file.get('Status')}")
                if test_file.get("ai_suggestions"):
                    print(f"   AI suggestion: {test_file['ai_suggestions'][0].get('SuggestedName')}")
    
    print("\n🎉 System test completed!")
    return True

if __name__ == "__main__":
    main()
