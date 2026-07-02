import time
import yaml
import logging
from collector import system_metrics
from collector.db_handler import DBHandler

def loadConfig(path="collector/config.yaml"):
    with open(path, 'r') as file:
        return yaml.safe_load(file)

def setupLogging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("system_metrics.log"),
            logging.StreamHandler()
        ]
    )
    logging.info("Logging is set up.")

def run_collector():
    setupLogging()
    config = loadConfig()
    db = DBHandler(config)
    db.connect()

    interval = config.get('collection_interval', 60)
    logging.info(f"Starting system metrics collection every {interval} seconds.")
    try:
        while True:
            cpu_metrics = system_metrics.collect_cpu_metrics()
            memory_metrics = system_metrics.collect_memory_metrics()
            disk_metrics = system_metrics.collect_disk_metrics()
            process_metrics = system_metrics.collect_process_metrics()

            logging.info(f"CPU Metrics: {cpu_metrics}")
            logging.info(f"Memory Metrics: {memory_metrics}")
            logging.info(f"Disk Metrics: {disk_metrics}")
            logging.info(f"Process Metrics: {process_metrics}")

            db.insert_cpu_metrics(cpu_metrics)
            db.insert_memory_metrics(memory_metrics)
            db.insert_disk_metrics(disk_metrics)
            db.insert_process_metrics(process_metrics)

            timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            #print(f"[{timestamp}] CPU Metrics: {cpu_metrics} | Memory Metrics: {memory_metrics} | Disk Metrics: {disk_metrics} | Process Metrics: {process_metrics}")

            time.sleep(interval)
    except KeyboardInterrupt:
        logging.info("Shutting down metrics collector.")
    except Exception as e:
        logging.error(f"An error occurred: {e}")
    finally:
        if db.connection:
            db.connection.close()
            logging.info("Database connection closed.")

if __name__ == "__main__":
    run_collector()