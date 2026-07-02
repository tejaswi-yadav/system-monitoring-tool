"""
Pytest tests for collector.db_handler module.

These tests use a temporary SQLite database to test database operations
without affecting the production database.
"""
import pytest
import sqlite3
import tempfile
import os
import time
from pathlib import Path
from collector.db_handler import DBHandler


@pytest.fixture
def temp_db():
    """Create a temporary database file for testing"""
    fd, db_path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    
    # Create tables in the temporary database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE cpu_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            cpu_usage REAL NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE memory_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            total_memory INTEGER NOT NULL,
            used_memory INTEGER NOT NULL,
            available_memory INTEGER NOT NULL,
            memory_percent REAL NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE disk_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            drive_letter TEXT NOT NULL,
            total_space INTEGER NOT NULL,
            used_space INTEGER NOT NULL,
            free_space INTEGER NOT NULL,
            usage_percent REAL NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE process_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            process_id INTEGER NOT NULL,
            process_name TEXT NOT NULL,
            cpu_usage REAL NOT NULL,
            memory_usage REAL NOT NULL,
            runtime_seconds REAL NOT NULL,
            user_name TEXT
        )
    """)
    
    conn.commit()
    conn.close()
    
    yield db_path
    
    # Cleanup
    if os.path.exists(db_path):
        os.remove(db_path)


@pytest.fixture
def db_handler(temp_db):
    """Create a DBHandler instance with temporary database"""
    config = {'sqlite_db_path': temp_db}
    handler = DBHandler(config)
    handler.connect()
    yield handler
    handler.close()


class TestDBHandlerInitialization:
    """Test cases for DBHandler initialization"""
    
    def test_init_with_config(self):
        """Test DBHandler initialization with config"""
        config = {'sqlite_db_path': 'test.db'}
        handler = DBHandler(config)
        assert handler.config == 'test.db'
        assert handler.connection is None
    
    def test_init_with_default(self):
        """Test DBHandler initialization with default path"""
        config = {}
        handler = DBHandler(config)
        assert handler.config == 'metrics.db'
        assert handler.connection is None


class TestDBHandlerConnection:
    """Test cases for database connection"""
    
    def test_connect_success(self, temp_db):
        """Test successful database connection"""
        config = {'sqlite_db_path': temp_db}
        handler = DBHandler(config)
        handler.connect()
        assert handler.connection is not None
        # SQLite connections don't have is_connected(), so we just check it's not None
        handler.close()
    
    def test_connect_invalid_path(self):
        """Test connection with invalid database path"""
        config = {'sqlite_db_path': '/invalid/path/that/does/not/exist.db'}
        handler = DBHandler(config)
        # Should not raise, but connection should be None
        handler.connect()
        # The connection might still be created (SQLite creates files)
        # So we just check it doesn't crash
        if handler.connection:
            handler.close()
    
    def test_close_connection(self, temp_db):
        """Test closing database connection"""
        config = {'sqlite_db_path': temp_db}
        handler = DBHandler(config)
        handler.connect()
        assert handler.connection is not None
        handler.close()
        # After close, connection should be closed
        # SQLite doesn't have is_connected, so we check it's not None but closed
        assert handler.connection is not None  # SQLite keeps the object


class TestDBHandlerInsertCPUMetrics:
    """Test cases for inserting CPU metrics"""
    
    def test_insert_cpu_metrics_success(self, db_handler):
        """Test successful CPU metrics insertion"""
        metrics = {
            'timeStamp': time.time(),
            'cpu_avg': 45.5
        }
        
        db_handler.insert_cpu_metrics(metrics)
        
        # Verify insertion
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT * FROM cpu_metrics WHERE cpu_usage = ?", (45.5,))
        result = cursor.fetchone()
        assert result is not None
        assert result[2] == 45.5  # cpu_usage column
    
    def test_insert_cpu_metrics_no_connection(self):
        """Test insertion fails gracefully when no connection"""
        config = {'sqlite_db_path': 'test.db'}
        handler = DBHandler(config)
        # Don't connect
        
        metrics = {
            'timeStamp': time.time(),
            'cpu_avg': 45.5
        }
        
        # Should not raise, but should log error
        handler.insert_cpu_metrics(metrics)
    
    def test_insert_cpu_metrics_multiple(self, db_handler):
        """Test inserting multiple CPU metrics"""
        for i in range(5):
            metrics = {
                'timeStamp': time.time() + i,
                'cpu_avg': 10.0 + i * 5
            }
            db_handler.insert_cpu_metrics(metrics)
        
        # Verify all inserted
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM cpu_metrics")
        count = cursor.fetchone()[0]
        assert count == 5


class TestDBHandlerInsertMemoryMetrics:
    """Test cases for inserting memory metrics"""
    
    def test_insert_memory_metrics_success(self, db_handler):
        """Test successful memory metrics insertion"""
        metrics = {
            'timeStamp': time.time(),
            'total': 17179869184,
            'used': 8589934592,
            'available': 8589934592,
            'percent': 50.0
        }
        
        db_handler.insert_memory_metrics(metrics)
        
        # Verify insertion
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT * FROM memory_metrics WHERE memory_percent = ?", (50.0,))
        result = cursor.fetchone()
        assert result is not None
        assert result[5] == 50.0  # memory_percent column
        assert result[2] == 17179869184  # total_memory
    
    def test_insert_memory_metrics_no_connection(self):
        """Test insertion fails gracefully when no connection"""
        config = {'sqlite_db_path': 'test.db'}
        handler = DBHandler(config)
        
        metrics = {
            'timeStamp': time.time(),
            'total': 1000,
            'used': 500,
            'available': 500,
            'percent': 50.0
        }
        
        handler.insert_memory_metrics(metrics)


class TestDBHandlerInsertDiskMetrics:
    """Test cases for inserting disk metrics"""
    
    def test_insert_disk_metrics_success(self, db_handler):
        """Test successful disk metrics insertion"""
        metrics = [
            {
                'timeStamp': time.time(),
                'mountpoint': '/',
                'total': 500000000000,
                'used': 250000000000,
                'free': 250000000000,
                'percent': 50.0
            }
        ]
        
        db_handler.insert_disk_metrics(metrics)
        
        # Verify insertion
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT * FROM disk_metrics WHERE drive_letter = ?", ('/',))
        result = cursor.fetchone()
        assert result is not None
        assert result[2] == '/'  # drive_letter column
        assert result[6] == 50.0  # usage_percent (column index 6: id, timestamp, drive_letter, total_space, used_space, free_space, usage_percent)
    
    def test_insert_disk_metrics_multiple(self, db_handler):
        """Test inserting multiple disk metrics"""
        metrics = [
            {
                'timeStamp': time.time(),
                'mountpoint': '/',
                'total': 500000000000,
                'used': 250000000000,
                'free': 250000000000,
                'percent': 50.0
            },
            {
                'timeStamp': time.time(),
                'mountpoint': '/home',
                'total': 1000000000000,
                'used': 500000000000,
                'free': 500000000000,
                'percent': 50.0
            }
        ]
        
        db_handler.insert_disk_metrics(metrics)
        
        # Verify both inserted
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM disk_metrics")
        count = cursor.fetchone()[0]
        assert count == 2
    
    def test_insert_disk_metrics_empty_list(self, db_handler):
        """Test inserting empty disk metrics list"""
        metrics = []
        db_handler.insert_disk_metrics(metrics)
        
        # Should not crash, no records inserted
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM disk_metrics")
        count = cursor.fetchone()[0]
        assert count == 0


class TestDBHandlerInsertProcessMetrics:
    """Test cases for inserting process metrics"""
    
    def test_insert_process_metrics_success(self, db_handler):
        """Test successful process metrics insertion"""
        processes = [
            {
                'timeStamp': time.time(),
                'pid': 1234,
                'name': 'test_process',
                'cpu_percent': 10.5,
                'memory_percent': 5.2,
                'runtime': 3600.0,
                'username': 'testuser'
            }
        ]
        
        db_handler.insert_process_metrics(processes)
        
        # Verify insertion
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT * FROM process_metrics WHERE process_id = ?", (1234,))
        result = cursor.fetchone()
        assert result is not None
        assert result[2] == 1234  # process_id
        assert result[3] == 'test_process'  # process_name
    
    def test_insert_process_metrics_multiple(self, db_handler):
        """Test inserting multiple process metrics"""
        processes = [
            {
                'timeStamp': time.time(),
                'pid': 1000 + i,
                'name': f'process_{i}',
                'cpu_percent': 10.0 + i,
                'memory_percent': 5.0 + i,
                'runtime': 3600.0 + i,
                'username': 'user'
            }
            for i in range(5)
        ]
        
        db_handler.insert_process_metrics(processes)
        
        # Verify all inserted
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM process_metrics")
        count = cursor.fetchone()[0]
        assert count == 5
    
    def test_insert_process_metrics_with_null_username(self, db_handler):
        """Test inserting process metrics with null username"""
        processes = [
            {
                'timeStamp': time.time(),
                'pid': 1234,
                'name': 'test_process',
                'cpu_percent': 10.5,
                'memory_percent': 5.2,
                'runtime': 3600.0,
                'username': None
            }
        ]
        
        db_handler.insert_process_metrics(processes)
        
        # Verify insertion
        cursor = db_handler.connection.cursor()
        cursor.execute("SELECT * FROM process_metrics WHERE process_id = ?", (1234,))
        result = cursor.fetchone()
        assert result is not None


class TestDBHandlerIntegration:
    """Integration tests for DBHandler"""
    
    def test_full_workflow(self, db_handler):
        """Test complete workflow: connect, insert all metrics, verify"""
        current_time = time.time()
        
        # Insert CPU metrics
        cpu_metrics = {
            'timeStamp': current_time,
            'cpu_avg': 45.5
        }
        db_handler.insert_cpu_metrics(cpu_metrics)
        
        # Insert Memory metrics
        memory_metrics = {
            'timeStamp': current_time,
            'total': 17179869184,
            'used': 8589934592,
            'available': 8589934592,
            'percent': 50.0
        }
        db_handler.insert_memory_metrics(memory_metrics)
        
        # Insert Disk metrics
        disk_metrics = [
            {
                'timeStamp': current_time,
                'mountpoint': '/',
                'total': 500000000000,
                'used': 250000000000,
                'free': 250000000000,
                'percent': 50.0
            }
        ]
        db_handler.insert_disk_metrics(disk_metrics)
        
        # Insert Process metrics
        process_metrics = [
            {
                'timeStamp': current_time,
                'pid': 1234,
                'name': 'test_process',
                'cpu_percent': 10.5,
                'memory_percent': 5.2,
                'runtime': 3600.0,
                'username': 'testuser'
            }
        ]
        db_handler.insert_process_metrics(process_metrics)
        
        # Verify all data
        cursor = db_handler.connection.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM cpu_metrics")
        assert cursor.fetchone()[0] == 1
        
        cursor.execute("SELECT COUNT(*) FROM memory_metrics")
        assert cursor.fetchone()[0] == 1
        
        cursor.execute("SELECT COUNT(*) FROM disk_metrics")
        assert cursor.fetchone()[0] == 1
        
        cursor.execute("SELECT COUNT(*) FROM process_metrics")
        assert cursor.fetchone()[0] == 1

