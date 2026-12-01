"""
SharePoint Performance Test - Before/After Comparison
======================================================
Tests the optimized lazy loading performance
"""

import requests
import time
import json

API_BASE = "http://localhost:8000"

def test_folder_loading():
    """Test folder loading with new optimizations"""
    
    print("="*100)
    print("🚀 SHAREPOINT PERFORMANCE TEST")
    print("="*100)
    
    # Test 1: Root folder load (should be FAST - folders only)
    print("\n\n📊 TEST 1: Root Folder Load (Folders Only)")
    print("-"*100)
    
    start = time.time()
    response = requests.post(
        f"{API_BASE}/api/sharepoint/folders",
        json={"folder_path": "", "connection_name": "sharepoint"}
    )
    elapsed = time.time() - start
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ SUCCESS")
        print(f"   Time: {elapsed:.2f}s")
        print(f"   Items: {data.get('total', 0)}")
        print(f"   Cached: {data.get('cached', False)}")
        print(f"   Response time (backend): {data.get('response_time_seconds', 0):.2f}s")
        
        # Show first few folders
        items = data.get('items', [])
        print(f"\n   First 5 folders:")
        for item in items[:5]:
            folder_icon = "📁" if item.get('isFolder') else "📄"
            print(f"   {folder_icon} {item.get('name')}")
        
        # Test 2: Cache hit (should be INSTANT)
        print("\n\n📊 TEST 2: Cache Hit Test (Same Request)")
        print("-"*100)
        
        start = time.time()
        response2 = requests.post(
            f"{API_BASE}/api/sharepoint/folders",
            json={"folder_path": "", "connection_name": "sharepoint"}
        )
        elapsed2 = time.time() - start
        
        if response2.status_code == 200:
            data2 = response2.json()
            print(f"✅ SUCCESS")
            print(f"   Time: {elapsed2:.2f}s")
            print(f"   Cached: {data2.get('cached', False)}")
            print(f"   Cache age: {data2.get('cache_age_seconds', 0):.1f}s")
            print(f"   Speed improvement: {(elapsed / elapsed2):.1f}x faster")
        
        # Test 3: Subfolder load
        if items and items[0].get('isFolder'):
            print("\n\n📊 TEST 3: Subfolder Load (Lazy)")
            print("-"*100)
            
            first_folder = items[0]
            folder_path = first_folder.get('path')
            
            start = time.time()
            response3 = requests.post(
                f"{API_BASE}/api/sharepoint/folders",
                json={"folder_path": folder_path, "connection_name": "sharepoint"}
            )
            elapsed3 = time.time() - start
            
            if response3.status_code == 200:
                data3 = response3.json()
                print(f"✅ SUCCESS - Loaded folder: {folder_path}")
                print(f"   Time: {elapsed3:.2f}s")
                print(f"   Items in folder: {data3.get('total', 0)}")
                print(f"   Response time (backend): {data3.get('response_time_seconds', 0):.2f}s")
                
                # Show first few items
                folder_items = data3.get('items', [])
                print(f"\n   First 5 items:")
                for item in folder_items[:5]:
                    icon = "📁" if item.get('isFolder') else "📄"
                    size = f"({item.get('size', 'N/A')})" if not item.get('isFolder') else ""
                    print(f"   {icon} {item.get('name')} {size}")
        
        # Test 4: Cache test for subfolder
        print("\n\n📊 TEST 4: Subfolder Cache Hit")
        print("-"*100)
        
        if items and items[0].get('isFolder'):
            folder_path = items[0].get('path')
            
            start = time.time()
            response4 = requests.post(
                f"{API_BASE}/api/sharepoint/folders",
                json={"folder_path": folder_path, "connection_name": "sharepoint"}
            )
            elapsed4 = time.time() - start
            
            if response4.status_code == 200:
                data4 = response4.json()
                print(f"✅ SUCCESS")
                print(f"   Time: {elapsed4:.2f}s")
                print(f"   Cached: {data4.get('cached', False)}")
                if data4.get('cached'):
                    print(f"   💾 Using cached data (no API call)")
        
        # Performance Summary
        print("\n\n" + "="*100)
        print("📈 PERFORMANCE SUMMARY")
        print("="*100)
        print(f"\n✅ Root folder load:      {elapsed:.2f}s")
        print(f"⚡ Cached root load:      {elapsed2:.2f}s (Speed: {(elapsed/elapsed2):.1f}x)")
        if items and items[0].get('isFolder'):
            print(f"📁 Subfolder load:       {elapsed3:.2f}s")
            print(f"💾 Cached subfolder:     {elapsed4:.2f}s")
        
        print(f"\n🎯 TARGET PERFORMANCE:")
        print(f"   Initial load: < 3s")
        print(f"   Cache hit: < 0.5s")
        print(f"   Folder expand: < 2s")
        
        print(f"\n🏆 RESULTS:")
        if elapsed < 3:
            print(f"   ✅ Initial load: PASS ({elapsed:.2f}s < 3s)")
        else:
            print(f"   ⚠️  Initial load: SLOW ({elapsed:.2f}s > 3s)")
        
        if elapsed2 < 0.5:
            print(f"   ✅ Cache hit: PASS ({elapsed2:.2f}s < 0.5s)")
        else:
            print(f"   ⚠️  Cache hit: Could be better ({elapsed2:.2f}s)")
        
        print("\n" + "="*100)
        
    else:
        print(f"❌ FAILED: {response.status_code}")
        print(f"   Error: {response.text}")

if __name__ == "__main__":
    test_folder_loading()
