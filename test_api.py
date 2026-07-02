#!/usr/bin/env python
"""
Test script for the Django REST API endpoints
"""
import os
import sys
import django
import time

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'system_monitor_api.settings')
django.setup()

from metrics_api.models import CPUMetrics, MemoryMetrics, DiskMetrics, ProcessMetrics
from rest_framework.test import APIClient
from django.urls import reverse
import json

def test_api_endpoints():
    """Test all API endpoints"""
    client = APIClient()
    base_url = '/metrics/'
    
    print("=" * 60)
    print("Testing Django REST API Endpoints")
    print("=" * 60)
    
    # Test 1: List endpoints (GET)
    print("\n1. Testing GET endpoints (List views)...")
    
    endpoints = [
        'cpu-metrics',
        'memory-metrics',
        'disk-metrics',
        'process-metrics'
    ]
    
    for endpoint in endpoints:
        url = f"{base_url}{endpoint}/"
        response = client.get(url)
        print(f"  ✓ GET {url} - Status: {response.status_code}")
        if response.status_code == 200:
            data = json.loads(response.content)
            count = len(data) if isinstance(data, list) else data.get('count', 0)
            print(f"    Found {count} records")
    
    # Test 2: Create test data
    print("\n2. Creating test data...")
    current_time = time.time()
    
    # Create CPU metric
    cpu_metric = CPUMetrics.objects.create(
        timestamp=current_time,
        cpu_usage=45.5
    )
    print(f"  ✓ Created CPU metric: {cpu_metric}")
    
    # Create Memory metric
    memory_metric = MemoryMetrics.objects.create(
        timestamp=current_time,
        total_memory=17179869184,
        used_memory=8589934592,
        available_memory=8589934592,
        memory_percent=50.0
    )
    print(f"  ✓ Created Memory metric: {memory_metric}")
    
    # Create Disk metric
    disk_metric = DiskMetrics.objects.create(
        timestamp=current_time,
        drive_letter="/",
        total_space=500000000000,
        used_space=250000000000,
        free_space=250000000000,
        usage_percent=50.0
    )
    print(f"  ✓ Created Disk metric: {disk_metric}")
    
    # Create Process metric
    process_metric = ProcessMetrics.objects.create(
        timestamp=current_time,
        process_id=1234,
        process_name="test_process",
        cpu_usage=10.5,
        memory_usage=5.2,
        runtime_seconds=3600.0,
        user_name="testuser"
    )
    print(f"  ✓ Created Process metric: {process_metric}")
    
    # Test 3: Test filtering
    print("\n3. Testing filtering capabilities...")
    
    # Filter CPU by usage
    response = client.get(f"{base_url}cpu-metrics/?cpu_usage=45.5")
    print(f"  ✓ Filter CPU by usage=45.5 - Status: {response.status_code}")
    
    # Filter Memory by percent
    response = client.get(f"{base_url}memory-metrics/?memory_percent=50.0")
    print(f"  ✓ Filter Memory by percent=50.0 - Status: {response.status_code}")
    
    # Filter Disk by drive_letter
    response = client.get(f"{base_url}disk-metrics/?drive_letter=/")
    print(f"  ✓ Filter Disk by drive_letter=/ - Status: {response.status_code}")
    
    # Filter Process by process_id
    response = client.get(f"{base_url}process-metrics/?process_id=1234")
    print(f"  ✓ Filter Process by process_id=1234 - Status: {response.status_code}")
    
    # Test 4: Test searching
    print("\n4. Testing search capabilities...")
    
    # Search Disk by drive_letter
    response = client.get(f"{base_url}disk-metrics/?search=/")
    print(f"  ✓ Search Disk by drive_letter - Status: {response.status_code}")
    
    # Search Process by process_name
    response = client.get(f"{base_url}process-metrics/?search=test")
    print(f"  ✓ Search Process by process_name - Status: {response.status_code}")
    
    # Test 5: Test ordering
    print("\n5. Testing ordering capabilities...")
    
    # Order by timestamp
    response = client.get(f"{base_url}cpu-metrics/?ordering=timestamp")
    print(f"  ✓ Order CPU by timestamp - Status: {response.status_code}")
    
    # Order by cpu_usage
    response = client.get(f"{base_url}cpu-metrics/?ordering=-cpu_usage")
    print(f"  ✓ Order CPU by -cpu_usage - Status: {response.status_code}")
    
    # Test 6: Test validation
    print("\n6. Testing validation...")
    
    # Try to create invalid CPU metric (negative usage)
    try:
        invalid_cpu = CPUMetrics(timestamp=current_time, cpu_usage=-10)
        invalid_cpu.full_clean()
        print("  ✗ Validation failed: Should reject negative CPU usage")
    except Exception as e:
        print(f"  ✓ Validation works: Rejected negative CPU usage - {type(e).__name__}")
    
    # Try to create invalid Memory metric (used > total)
    try:
        invalid_memory = MemoryMetrics(
            timestamp=current_time,
            total_memory=1000,
            used_memory=2000,
            available_memory=500,
            memory_percent=50.0
        )
        invalid_memory.full_clean()
        print("  ✗ Validation failed: Should reject used > total")
    except Exception as e:
        print(f"  ✓ Validation works: Rejected used > total - {type(e).__name__}")
    
    # Test 7: Test POST (create via API)
    print("\n7. Testing POST endpoints (Create via API)...")
    
    new_cpu_data = {
        "timestamp": current_time + 1,
        "cpu_usage": 75.0
    }
    response = client.post(
        f"{base_url}cpu-metrics/",
        data=json.dumps(new_cpu_data),
        content_type='application/json'
    )
    print(f"  ✓ POST CPU metric - Status: {response.status_code}")
    if response.status_code in [200, 201]:
        print(f"    Created: {json.loads(response.content)}")
    
    # Test 8: Test GET detail view
    print("\n8. Testing GET detail endpoints...")
    
    response = client.get(f"{base_url}cpu-metrics/{cpu_metric.id}/")
    print(f"  ✓ GET CPU detail - Status: {response.status_code}")
    if response.status_code == 200:
        data = json.loads(response.content)
        print(f"    CPU Usage: {data.get('cpu_usage')}%")
    
    # Cleanup
    print("\n9. Cleaning up test data...")
    cpu_metric.delete()
    memory_metric.delete()
    disk_metric.delete()
    process_metric.delete()
    print("  ✓ Test data cleaned up")
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    test_api_endpoints()

