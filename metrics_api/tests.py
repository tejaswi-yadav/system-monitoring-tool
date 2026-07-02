"""
Django TestCase for metrics_api endpoints and models.

This uses Django's built-in unittest framework with proper test isolation,
assertions, and automatic database cleanup.
"""
import time
from django.test import TestCase
from django.core.exceptions import ValidationError
from rest_framework.test import APIClient
from rest_framework import status
from .models import CPUMetrics, MemoryMetrics, DiskMetrics, ProcessMetrics


class CPUMetricsTestCase(TestCase):
    """Test cases for CPU metrics API endpoints and model validation"""
    
    def setUp(self):
        """Set up test data before each test method"""
        self.client = APIClient()
        self.base_url = '/metrics/cpu-metrics/'
        self.current_time = time.time()
        
        # Create test CPU metric
        self.cpu_metric = CPUMetrics.objects.create(
            timestamp=self.current_time,
            cpu_usage=45.5
        )
    
    def test_list_cpu_metrics(self):
        """Test GET request to list all CPU metrics"""
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_get_cpu_metric_detail(self):
        """Test GET request to retrieve a specific CPU metric"""
        url = f"{self.base_url}{self.cpu_metric.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['cpu_usage'], 45.5)
        self.assertEqual(response.data['timestamp'], self.current_time)
    
    def test_create_cpu_metric(self):
        """Test POST request to create a new CPU metric"""
        data = {
            'timestamp': self.current_time + 1,
            'cpu_usage': 75.0
        }
        response = self.client.post(self.base_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['cpu_usage'], 75.0)
        self.assertTrue(CPUMetrics.objects.filter(cpu_usage=75.0).exists())
    
    def test_filter_cpu_metrics_by_usage(self):
        """Test filtering CPU metrics by cpu_usage"""
        # Create another metric with different usage
        CPUMetrics.objects.create(
            timestamp=self.current_time + 2,
            cpu_usage=80.0
        )
        
        response = self.client.get(f"{self.base_url}?cpu_usage=45.5")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['cpu_usage'], 45.5)
    
    def test_order_cpu_metrics_by_timestamp(self):
        """Test ordering CPU metrics by timestamp"""
        # Create another metric
        CPUMetrics.objects.create(
            timestamp=self.current_time + 10,
            cpu_usage=60.0
        )
        
        response = self.client.get(f"{self.base_url}?ordering=timestamp")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        timestamps = [item['timestamp'] for item in response.data]
        self.assertEqual(timestamps, sorted(timestamps))
    
    def test_order_cpu_metrics_by_usage_descending(self):
        """Test ordering CPU metrics by cpu_usage descending"""
        CPUMetrics.objects.create(
            timestamp=self.current_time + 2,
            cpu_usage=80.0
        )
        
        response = self.client.get(f"{self.base_url}?ordering=-cpu_usage")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        usages = [item['cpu_usage'] for item in response.data]
        self.assertEqual(usages, sorted(usages, reverse=True))
    
    def test_cpu_metric_validation_negative_usage(self):
        """Test that negative CPU usage is rejected"""
        invalid_cpu = CPUMetrics(timestamp=self.current_time, cpu_usage=-10)
        with self.assertRaises(ValidationError):
            invalid_cpu.full_clean()
    
    def test_cpu_metric_validation_negative_timestamp(self):
        """Test that negative timestamp is rejected"""
        invalid_cpu = CPUMetrics(timestamp=-1, cpu_usage=50.0)
        with self.assertRaises(ValidationError):
            invalid_cpu.full_clean()
    
    def test_update_cpu_metric(self):
        """Test PUT request to update a CPU metric"""
        url = f"{self.base_url}{self.cpu_metric.id}/"
        data = {
            'timestamp': self.current_time + 5,
            'cpu_usage': 90.0
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.cpu_metric.refresh_from_db()
        self.assertEqual(self.cpu_metric.cpu_usage, 90.0)
    
    def test_delete_cpu_metric(self):
        """Test DELETE request to remove a CPU metric"""
        url = f"{self.base_url}{self.cpu_metric.id}/"
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(CPUMetrics.objects.filter(id=self.cpu_metric.id).exists())


class MemoryMetricsTestCase(TestCase):
    """Test cases for memory metrics API endpoints and model validation"""
    
    def setUp(self):
        """Set up test data before each test method"""
        self.client = APIClient()
        self.base_url = '/metrics/memory-metrics/'
        self.current_time = time.time()
        
        # Create test memory metric
        self.memory_metric = MemoryMetrics.objects.create(
            timestamp=self.current_time,
            total_memory=17179869184,
            used_memory=8589934592,
            available_memory=8589934592,
            memory_percent=50.0
        )
    
    def test_list_memory_metrics(self):
        """Test GET request to list all memory metrics"""
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_get_memory_metric_detail(self):
        """Test GET request to retrieve a specific memory metric"""
        url = f"{self.base_url}{self.memory_metric.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['memory_percent'], 50.0)
        self.assertEqual(response.data['total_memory'], 17179869184)
    
    def test_create_memory_metric(self):
        """Test POST request to create a new memory metric"""
        data = {
            'timestamp': self.current_time + 1,
            'total_memory': 16000000000,
            'used_memory': 8000000000,
            'available_memory': 8000000000,
            'memory_percent': 50.0
        }
        response = self.client.post(self.base_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['memory_percent'], 50.0)
    
    def test_filter_memory_metrics_by_percent(self):
        """Test filtering memory metrics by memory_percent"""
        response = self.client.get(f"{self.base_url}?memory_percent=50.0")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['memory_percent'], 50.0)
    
    def test_filter_memory_metrics_by_total_memory(self):
        """Test filtering memory metrics by total_memory"""
        response = self.client.get(f"{self.base_url}?total_memory=17179869184")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_memory_metric_validation_used_exceeds_total(self):
        """Test that used_memory exceeding total_memory is rejected"""
        invalid_memory = MemoryMetrics(
            timestamp=self.current_time,
            total_memory=1000,
            used_memory=2000,
            available_memory=500,
            memory_percent=50.0
        )
        with self.assertRaises(ValidationError):
            invalid_memory.full_clean()
    
    def test_memory_metric_validation_negative_values(self):
        """Test that negative memory values are rejected"""
        invalid_memory = MemoryMetrics(
            timestamp=self.current_time,
            total_memory=-1000,
            used_memory=500,
            available_memory=500,
            memory_percent=50.0
        )
        with self.assertRaises(ValidationError):
            invalid_memory.full_clean()


class DiskMetricsTestCase(TestCase):
    """Test cases for disk metrics API endpoints and model validation"""
    
    def setUp(self):
        """Set up test data before each test method"""
        self.client = APIClient()
        self.base_url = '/metrics/disk-metrics/'
        self.current_time = time.time()
        
        # Create test disk metric
        self.disk_metric = DiskMetrics.objects.create(
            timestamp=self.current_time,
            drive_letter="/",
            total_space=500000000000,
            used_space=250000000000,
            free_space=250000000000,
            usage_percent=50.0
        )
    
    def test_list_disk_metrics(self):
        """Test GET request to list all disk metrics"""
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_get_disk_metric_detail(self):
        """Test GET request to retrieve a specific disk metric"""
        url = f"{self.base_url}{self.disk_metric.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['drive_letter'], "/")
        self.assertEqual(response.data['usage_percent'], 50.0)
    
    def test_create_disk_metric(self):
        """Test POST request to create a new disk metric"""
        data = {
            'timestamp': self.current_time + 1,
            'drive_letter': '/home',
            'total_space': 1000000000000,
            'used_space': 500000000000,
            'free_space': 500000000000,
            'usage_percent': 50.0
        }
        response = self.client.post(self.base_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['drive_letter'], '/home')
    
    def test_filter_disk_metrics_by_drive_letter(self):
        """Test filtering disk metrics by drive_letter"""
        response = self.client.get(f"{self.base_url}?drive_letter=/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['drive_letter'], "/")
    
    def test_search_disk_metrics_by_drive_letter(self):
        """Test searching disk metrics by drive_letter"""
        response = self.client.get(f"{self.base_url}?search=/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_order_disk_metrics_by_usage_percent(self):
        """Test ordering disk metrics by usage_percent"""
        DiskMetrics.objects.create(
            timestamp=self.current_time + 2,
            drive_letter="/tmp",
            total_space=100000000000,
            used_space=80000000000,
            free_space=20000000000,
            usage_percent=80.0
        )
        
        response = self.client.get(f"{self.base_url}?ordering=-usage_percent")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        usages = [item['usage_percent'] for item in response.data]
        self.assertEqual(usages, sorted(usages, reverse=True))
    
    def test_disk_metric_validation_used_exceeds_total(self):
        """Test that used_space exceeding total_space is rejected"""
        invalid_disk = DiskMetrics(
            timestamp=self.current_time,
            drive_letter="/",
            total_space=1000,
            used_space=2000,
            free_space=500,
            usage_percent=50.0
        )
        with self.assertRaises(ValidationError):
            invalid_disk.full_clean()
    
    def test_disk_metric_validation_negative_values(self):
        """Test that negative disk space values are rejected"""
        invalid_disk = DiskMetrics(
            timestamp=self.current_time,
            drive_letter="/",
            total_space=-1000,
            used_space=500,
            free_space=500,
            usage_percent=50.0
        )
        with self.assertRaises(ValidationError):
            invalid_disk.full_clean()


class ProcessMetricsTestCase(TestCase):
    """Test cases for process metrics API endpoints and model validation"""
    
    def setUp(self):
        """Set up test data before each test method"""
        self.client = APIClient()
        self.base_url = '/metrics/process-metrics/'
        self.current_time = time.time()
        
        # Create test process metric
        self.process_metric = ProcessMetrics.objects.create(
            timestamp=self.current_time,
            process_id=1234,
            process_name="test_process",
            cpu_usage=10.5,
            memory_usage=5.2,
            runtime_seconds=3600.0,
            user_name="testuser"
        )
    
    def test_list_process_metrics(self):
        """Test GET request to list all process metrics"""
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_get_process_metric_detail(self):
        """Test GET request to retrieve a specific process metric"""
        url = f"{self.base_url}{self.process_metric.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['process_id'], 1234)
        self.assertEqual(response.data['process_name'], "test_process")
    
    def test_create_process_metric(self):
        """Test POST request to create a new process metric"""
        data = {
            'timestamp': self.current_time + 1,
            'process_id': 5678,
            'process_name': 'new_process',
            'cpu_usage': 15.0,
            'memory_usage': 8.0,
            'runtime_seconds': 7200.0,
            'user_name': 'newuser'
        }
        response = self.client.post(self.base_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['process_name'], 'new_process')
    
    def test_filter_process_metrics_by_process_id(self):
        """Test filtering process metrics by process_id"""
        response = self.client.get(f"{self.base_url}?process_id=1234")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['process_id'], 1234)
    
    def test_filter_process_metrics_by_process_name(self):
        """Test filtering process metrics by process_name"""
        response = self.client.get(f"{self.base_url}?process_name=test")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_search_process_metrics_by_name(self):
        """Test searching process metrics by process_name"""
        response = self.client.get(f"{self.base_url}?search=test")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_search_process_metrics_by_user_name(self):
        """Test searching process metrics by user_name"""
        response = self.client.get(f"{self.base_url}?search=testuser")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_order_process_metrics_by_cpu_usage(self):
        """Test ordering process metrics by cpu_usage"""
        ProcessMetrics.objects.create(
            timestamp=self.current_time + 2,
            process_id=9999,
            process_name="high_cpu_process",
            cpu_usage=90.0,
            memory_usage=10.0,
            runtime_seconds=100.0,
            user_name="user1"
        )
        
        response = self.client.get(f"{self.base_url}?ordering=-cpu_usage")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cpu_usages = [item['cpu_usage'] for item in response.data]
        self.assertEqual(cpu_usages, sorted(cpu_usages, reverse=True))
    
    def test_process_metric_validation_negative_process_id(self):
        """Test that negative process_id is rejected"""
        invalid_process = ProcessMetrics(
            timestamp=self.current_time,
            process_id=-1,
            process_name="test",
            cpu_usage=10.0,
            memory_usage=5.0,
            runtime_seconds=100.0
        )
        with self.assertRaises(ValidationError):
            invalid_process.full_clean()
    
    def test_process_metric_validation_cpu_usage_exceeds_100(self):
        """Test that cpu_usage exceeding 100 is rejected"""
        invalid_process = ProcessMetrics(
            timestamp=self.current_time,
            process_id=1234,
            process_name="test",
            cpu_usage=150.0,
            memory_usage=5.0,
            runtime_seconds=100.0
        )
        with self.assertRaises(ValidationError):
            invalid_process.full_clean()
    
    def test_process_metric_validation_negative_runtime(self):
        """Test that negative runtime_seconds is rejected"""
        invalid_process = ProcessMetrics(
            timestamp=self.current_time,
            process_id=1234,
            process_name="test",
            cpu_usage=10.0,
            memory_usage=5.0,
            runtime_seconds=-100.0
        )
        with self.assertRaises(ValidationError):
            invalid_process.full_clean()


class APIIntegrationTestCase(TestCase):
    """Integration tests for API endpoints working together"""
    
    def setUp(self):
        """Set up test data"""
        self.client = APIClient()
        self.current_time = time.time()
    
    def test_all_endpoints_accessible(self):
        """Test that all API endpoints are accessible"""
        endpoints = [
            '/metrics/cpu-metrics/',
            '/metrics/memory-metrics/',
            '/metrics/disk-metrics/',
            '/metrics/process-metrics/',
        ]
        
        for endpoint in endpoints:
            response = self.client.get(endpoint)
            self.assertEqual(
                response.status_code,
                status.HTTP_200_OK,
                f"Endpoint {endpoint} should return 200 OK"
            )
    
    def test_crud_operations_workflow(self):
        """Test complete CRUD workflow for CPU metrics"""
        base_url = '/metrics/cpu-metrics/'
        
        # Create
        data = {
            'timestamp': self.current_time,
            'cpu_usage': 50.0
        }
        create_response = self.client.post(base_url, data, format='json')
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        metric_id = create_response.data['id']
        
        # Read
        read_response = self.client.get(f"{base_url}{metric_id}/")
        self.assertEqual(read_response.status_code, status.HTTP_200_OK)
        self.assertEqual(read_response.data['cpu_usage'], 50.0)
        
        # Update
        update_data = {'timestamp': self.current_time, 'cpu_usage': 75.0}
        update_response = self.client.put(f"{base_url}{metric_id}/", update_data, format='json')
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data['cpu_usage'], 75.0)
        
        # Delete
        delete_response = self.client.delete(f"{base_url}{metric_id}/")
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Verify deletion
        verify_response = self.client.get(f"{base_url}{metric_id}/")
        self.assertEqual(verify_response.status_code, status.HTTP_404_NOT_FOUND)
