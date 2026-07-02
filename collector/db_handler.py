import sqlite3
from sqlite3 import Error
import logging

class DBHandler:
    def __init__(self,config):
        self.config = config.get('sqlite_db_path', 'metrics.db')
        self.connection = None

    def connect(self):
        try:
            self.connection = sqlite3.connect(self.config, check_same_thread=False)
            logging.info("Connected to the database")
        except Error as e:
            logging.error(f"Error connecting to database: {e}")
            self.connection = None

    def insert_cpu_metrics(self, metrics):
        if self.connection is None:
            logging.error("No database connection")
            return
        try:
            cursor = self.connection.cursor()
            sql = """INSERT INTO cpu_metrics (timestamp, cpu_usage) 
                     VALUES (?, ?)"""
            values = (metrics['timeStamp'], metrics['cpu_avg'])
            cursor.execute(sql, values)
            self.connection.commit()
            logging.info("CPU metrics inserted successfully")
        except Error as e:
            logging.error(f"Error inserting CPU metrics: {e}")
    
    def insert_memory_metrics(self, metrics):
        if self.connection is None:
            logging.error("No database connection")
            return
        try:
            cursor = self.connection.cursor()
            sql = """INSERT INTO memory_metrics (timestamp, total_memory, used_memory, available_memory, memory_percent) 
                     VALUES (?, ?, ?, ?, ?)"""
            values = (metrics['timeStamp'], metrics['total'], metrics['used'], metrics['available'], 
                        metrics['percent'])
            cursor.execute(sql, values)
            self.connection.commit()
            logging.info("Memory metrics inserted successfully")
        except Error as e:
            logging.error(f"Error inserting memory metrics: {e}")
    
    def insert_disk_metrics(self, metrics):
        if self.connection is None:
            logging.error("No database connection")
            return
        try:
            cursor = self.connection.cursor()
            sql = """INSERT INTO disk_metrics (timestamp, drive_letter, total_space, used_space, free_space, usage_percent) 
                     VALUES (?, ?, ?, ?, ?, ?)"""
            for disk in metrics:
                values = (disk['timeStamp'], disk['mountpoint'], disk['total'], 
                          disk['used'], disk['free'], disk['percent'])
                cursor.execute(sql, values)
            self.connection.commit()
            logging.info("Disk metrics inserted successfully")
        except Error as e:
            logging.error(f"Error inserting disk metrics: {e}")
    
    def insert_process_metrics(self, processes):
        if self.connection is None:
            logging.error("No database connection")
            return
        try:
            cursor = self.connection.cursor()
            sql = """INSERT INTO process_metrics (timestamp, process_id, process_name, cpu_usage, memory_usage, runtime_seconds, user_name) 
                     VALUES (?, ?, ?, ?, ?, ?, ?)"""
            for proc in processes:
                values = (proc['timeStamp'],proc['pid'], proc['name'], proc['cpu_percent'], 
                          proc['memory_percent'], proc['runtime'], proc['username'])
                cursor.execute(sql, values)
            self.connection.commit()
            logging.info("Process metrics inserted successfully")
        except Error as e:
            logging.error(f"Error inserting process metrics: {e}")
    
    def close(self):
        if self.connection:
            self.connection.close()
            logging.info("Database connection closed")
