"""
Pytest tests for collector.system_metrics module.

These tests use mocking to avoid actually querying system resources,
making tests fast and deterministic.
"""
import pytest
import time
from unittest.mock import Mock, patch, MagicMock
from collector import system_metrics


class TestCollectCPUMetrics:
    """Test cases for collect_cpu_metrics function"""
    
    @patch('collector.system_metrics.psutil.cpu_percent')
    @patch('collector.system_metrics.time.time')
    def test_collect_cpu_metrics_success(self, mock_time, mock_cpu_percent):
        """Test successful CPU metrics collection"""
        # Setup mocks
        mock_time.return_value = 1234567890.0
        mock_cpu_percent.return_value = [25.0, 30.0, 35.0, 40.0]
        
        # Execute
        result = system_metrics.collect_cpu_metrics()
        
        # Assert
        assert result['timeStamp'] == 1234567890.0
        assert result['cpu_percent'] == [25.0, 30.0, 35.0, 40.0]
        assert result['cpu_avg'] == 32.5  # (25 + 30 + 35 + 40) / 4
        mock_cpu_percent.assert_called_once_with(interval=1, percpu=True)
    
    @patch('collector.system_metrics.psutil.cpu_percent')
    @patch('collector.system_metrics.time.time')
    def test_collect_cpu_metrics_single_core(self, mock_time, mock_cpu_percent):
        """Test CPU metrics collection with single core"""
        mock_time.return_value = 1234567890.0
        mock_cpu_percent.return_value = [50.0]
        
        result = system_metrics.collect_cpu_metrics()
        
        assert result['cpu_avg'] == 50.0
        assert len(result['cpu_percent']) == 1
    
    @patch('collector.system_metrics.psutil.cpu_percent')
    @patch('collector.system_metrics.time.time')
    def test_collect_cpu_metrics_multiple_cores(self, mock_time, mock_cpu_percent):
        """Test CPU metrics collection with multiple cores"""
        mock_time.return_value = 1234567890.0
        mock_cpu_percent.return_value = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0]
        
        result = system_metrics.collect_cpu_metrics()
        
        assert len(result['cpu_percent']) == 8
        assert result['cpu_avg'] == 45.0  # (10+20+30+40+50+60+70+80) / 8


class TestCollectMemoryMetrics:
    """Test cases for collect_memory_metrics function"""
    
    @patch('collector.system_metrics.psutil.virtual_memory')
    @patch('collector.system_metrics.time.time')
    def test_collect_memory_metrics_success(self, mock_time, mock_virtual_memory):
        """Test successful memory metrics collection"""
        # Setup mocks
        mock_time.return_value = 1234567890.0
        mock_mem = Mock()
        mock_mem.total = 17179869184  # 16 GB
        mock_mem.available = 8589934592  # 8 GB
        mock_mem.used = 8589934592  # 8 GB
        mock_mem.free = 4294967296  # 4 GB
        mock_mem.percent = 50.0
        mock_virtual_memory.return_value = mock_mem
        
        # Execute
        result = system_metrics.collect_memory_metrics()
        
        # Assert
        assert result['timeStamp'] == 1234567890.0
        assert result['total'] == 17179869184
        assert result['available'] == 8589934592
        assert result['used'] == 8589934592
        assert result['free'] == 4294967296
        assert result['percent'] == 50.0
        mock_virtual_memory.assert_called_once()
    
    @patch('collector.system_metrics.psutil.virtual_memory')
    @patch('collector.system_metrics.time.time')
    def test_collect_memory_metrics_different_values(self, mock_time, mock_virtual_memory):
        """Test memory metrics with different values"""
        mock_time.return_value = 1234567890.0
        mock_mem = Mock()
        mock_mem.total = 8000000000
        mock_mem.available = 4000000000
        mock_mem.used = 3000000000
        mock_mem.free = 1000000000
        mock_mem.percent = 37.5
        mock_virtual_memory.return_value = mock_mem
        
        result = system_metrics.collect_memory_metrics()
        
        assert result['percent'] == 37.5
        assert result['total'] == 8000000000


class TestCollectDiskMetrics:
    """Test cases for collect_disk_metrics function"""
    
    @patch('collector.system_metrics.psutil.disk_usage')
    @patch('collector.system_metrics.psutil.disk_partitions')
    @patch('collector.system_metrics.time.time')
    def test_collect_disk_metrics_success(self, mock_time, mock_partitions, mock_usage):
        """Test successful disk metrics collection"""
        # Setup mocks
        mock_time.return_value = 1234567890.0
        
        # Mock partition
        mock_partition = Mock()
        mock_partition.mountpoint = "/"
        
        # Mock disk usage
        mock_usage_obj = Mock()
        mock_usage_obj.total = 500000000000
        mock_usage_obj.used = 250000000000
        mock_usage_obj.free = 250000000000
        mock_usage_obj.percent = 50.0
        
        mock_partitions.return_value = [mock_partition]
        mock_usage.return_value = mock_usage_obj
        
        # Execute
        result = system_metrics.collect_disk_metrics()
        
        # Assert
        assert len(result) == 1
        assert result[0]['timeStamp'] == 1234567890.0
        assert result[0]['mountpoint'] == "/"
        assert result[0]['total'] == 500000000000
        assert result[0]['used'] == 250000000000
        assert result[0]['free'] == 250000000000
        assert result[0]['percent'] == 50.0
    
    @patch('collector.system_metrics.psutil.disk_usage')
    @patch('collector.system_metrics.psutil.disk_partitions')
    @patch('collector.system_metrics.time.time')
    def test_collect_disk_metrics_multiple_partitions(self, mock_time, mock_partitions, mock_usage):
        """Test disk metrics collection with multiple partitions"""
        mock_time.return_value = 1234567890.0
        
        # Mock multiple partitions
        mock_partition1 = Mock()
        mock_partition1.mountpoint = "/"
        mock_partition2 = Mock()
        mock_partition2.mountpoint = "/home"
        
        # Mock disk usage
        mock_usage_obj = Mock()
        mock_usage_obj.total = 500000000000
        mock_usage_obj.used = 250000000000
        mock_usage_obj.free = 250000000000
        mock_usage_obj.percent = 50.0
        
        mock_partitions.return_value = [mock_partition1, mock_partition2]
        mock_usage.return_value = mock_usage_obj
        
        result = system_metrics.collect_disk_metrics()
        
        assert len(result) == 2
        assert result[0]['mountpoint'] == "/"
        assert result[1]['mountpoint'] == "/home"
    
    @patch('collector.system_metrics.psutil.disk_usage')
    @patch('collector.system_metrics.psutil.disk_partitions')
    @patch('collector.system_metrics.time.time')
    def test_collect_disk_metrics_permission_error(self, mock_time, mock_partitions, mock_usage):
        """Test disk metrics collection handles PermissionError gracefully"""
        mock_time.return_value = 1234567890.0
        
        mock_partition = Mock()
        mock_partition.mountpoint = "/protected"
        mock_partitions.return_value = [mock_partition]
        mock_usage.side_effect = PermissionError("Access denied")
        
        result = system_metrics.collect_disk_metrics()
        
        # Should return empty list when permission error occurs
        assert result == []
    
    @patch('collector.system_metrics.psutil.disk_usage')
    @patch('collector.system_metrics.psutil.disk_partitions')
    @patch('collector.system_metrics.time.time')
    def test_collect_disk_metrics_generic_exception(self, mock_time, mock_partitions, mock_usage):
        """Test disk metrics collection handles generic exceptions"""
        mock_time.return_value = 1234567890.0
        
        mock_partition = Mock()
        mock_partition.mountpoint = "/"
        mock_partitions.return_value = [mock_partition]
        mock_usage.side_effect = Exception("Generic error")
        
        # Should not raise, but return empty list
        result = system_metrics.collect_disk_metrics()
        assert isinstance(result, list)


class TestCollectProcessMetrics:
    """Test cases for collect_process_metrics function"""
    
    @patch('collector.system_metrics.psutil.process_iter')
    @patch('collector.system_metrics.time.time')
    def test_collect_process_metrics_success(self, mock_time, mock_process_iter):
        """Test successful process metrics collection"""
        mock_time.return_value = 1234567890.0
        
        # Mock process
        mock_proc = Mock()
        mock_proc.info = {
            'pid': 1234,
            'name': 'test_process',
            'username': 'testuser',
            'cpu_percent': 10.5,
            'memory_percent': 5.2
        }
        mock_proc.create_time.return_value = 1234567890.0 - 3600  # 1 hour ago
        
        mock_process_iter.return_value = [mock_proc]
        
        result = system_metrics.collect_process_metrics(limit=10)
        
        assert len(result) == 1
        assert result[0]['pid'] == 1234
        assert result[0]['name'] == 'test_process'
        assert result[0]['username'] == 'testuser'
        assert result[0]['cpu_percent'] == 10.5
        assert result[0]['memory_percent'] == 5.2
        assert result[0]['timeStamp'] == 1234567890.0
        assert result[0]['runtime'] == pytest.approx(3600.0, rel=1e-3)
    
    @patch('collector.system_metrics.psutil.process_iter')
    @patch('collector.system_metrics.time.time')
    def test_collect_process_metrics_with_limit(self, mock_time, mock_process_iter):
        """Test process metrics collection respects limit"""
        mock_time.return_value = 1234567890.0
        
        # Create 5 mock processes
        mock_procs = []
        for i in range(5):
            mock_proc = Mock()
            mock_proc.info = {
                'pid': 1000 + i,
                'name': f'process_{i}',
                'username': 'user',
                'cpu_percent': 10.0 + i,
                'memory_percent': 5.0 + i
            }
            mock_proc.create_time.return_value = 1234567890.0 - 3600
            mock_procs.append(mock_proc)
        
        mock_process_iter.return_value = mock_procs
        
        result = system_metrics.collect_process_metrics(limit=3)
        
        assert len(result) == 3
    
    @patch('collector.system_metrics.psutil.process_iter')
    @patch('collector.system_metrics.time.time')
    def test_collect_process_metrics_skips_none_values(self, mock_time, mock_process_iter):
        """Test that processes with None values are skipped"""
        mock_time.return_value = 1234567890.0
        
        # Process with None CPU
        mock_proc1 = Mock()
        mock_proc1.info = {
            'pid': 1,
            'name': 'proc1',
            'username': 'user',
            'cpu_percent': None,
            'memory_percent': 5.0
        }
        
        # Process with None memory
        mock_proc2 = Mock()
        mock_proc2.info = {
            'pid': 2,
            'name': 'proc2',
            'username': 'user',
            'cpu_percent': 10.0,
            'memory_percent': None
        }
        
        # Valid process
        mock_proc3 = Mock()
        mock_proc3.info = {
            'pid': 3,
            'name': 'proc3',
            'username': 'user',
            'cpu_percent': 10.0,
            'memory_percent': 5.0
        }
        mock_proc3.create_time.return_value = 1234567890.0 - 3600
        
        mock_process_iter.return_value = [mock_proc1, mock_proc2, mock_proc3]
        
        result = system_metrics.collect_process_metrics(limit=10)
        
        # Should only include the valid process
        assert len(result) == 1
        assert result[0]['pid'] == 3
    
    @patch('collector.system_metrics.psutil.process_iter')
    @patch('collector.system_metrics.time.time')
    def test_collect_process_metrics_handles_access_denied(self, mock_time, mock_process_iter):
        """Test that AccessDenied exceptions are handled gracefully"""
        import psutil
        mock_time.return_value = 1234567890.0
        
        # Process that raises AccessDenied
        mock_proc1 = Mock()
        mock_proc1.info = {
            'pid': 1,
            'name': 'protected_proc',
            'username': 'user',
            'cpu_percent': 10.0,
            'memory_percent': 5.0
        }
        mock_proc1.create_time.side_effect = psutil.AccessDenied(1)
        
        # Valid process
        mock_proc2 = Mock()
        mock_proc2.info = {
            'pid': 2,
            'name': 'valid_proc',
            'username': 'user',
            'cpu_percent': 10.0,
            'memory_percent': 5.0
        }
        mock_proc2.create_time.return_value = 1234567890.0 - 3600
        
        mock_process_iter.return_value = [mock_proc1, mock_proc2]
        
        result = system_metrics.collect_process_metrics(limit=10)
        
        # Should only include the valid process
        assert len(result) == 1
        assert result[0]['pid'] == 2
    
    @patch('collector.system_metrics.psutil.process_iter')
    @patch('collector.system_metrics.time.time')
    def test_collect_process_metrics_handles_no_such_process(self, mock_time, mock_process_iter):
        """Test that NoSuchProcess exceptions are handled gracefully"""
        import psutil
        mock_time.return_value = 1234567890.0
        
        mock_proc = Mock()
        mock_proc.info = {
            'pid': 1,
            'name': 'proc',
            'username': 'user',
            'cpu_percent': 10.0,
            'memory_percent': 5.0
        }
        mock_proc.create_time.side_effect = psutil.NoSuchProcess(1)
        
        mock_process_iter.return_value = [mock_proc]
        
        result = system_metrics.collect_process_metrics(limit=10)
        
        # Should return empty list when all processes raise exceptions
        assert len(result) == 0

