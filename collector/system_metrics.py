import psutil
import time

def collect_cpu_metrics():
    cpu_percent = psutil.cpu_percent(interval=1,percpu=True)
    return {
        "timeStamp": time.time(),
        "cpu_percent": cpu_percent,
        "cpu_avg": sum(cpu_percent) / len(cpu_percent)
    }

def collect_memory_metrics():
    virtual_mem = psutil.virtual_memory()
    return {
        "timeStamp": time.time(),
        "total": virtual_mem.total,
        "available": virtual_mem.available,
        "used": virtual_mem.used,
        "free": virtual_mem.free,
        "percent": virtual_mem.percent
        
    }

def collect_disk_metrics():
    disk_partitions = psutil.disk_partitions()
    disk_data = []
    try:
        for partition in disk_partitions:
            usage = psutil.disk_usage(partition.mountpoint)
            disk_data.append({
                "timeStamp": time.time(),
                "mountpoint": partition.mountpoint,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": usage.percent
            })
    except PermissionError:
        pass
    except Exception as e:
        print(f"Error collecting disk metrics: {e}")
    return disk_data

def collect_process_metrics(limit=10):
    processes = []
    current_time = time.time()
    for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent']):
        try:
            # Skip processes with None values for required fields
            if proc.info['cpu_percent'] is None or proc.info['memory_percent'] is None:
                continue
                
            processes.append({
                "timeStamp": current_time,
                "pid": proc.info['pid'],
                "name": proc.info['name'],
                "username": proc.info['username'],
                "cpu_percent": proc.info['cpu_percent'],
                "memory_percent": proc.info['memory_percent'],
                "runtime": time.time() - proc.create_time()
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            # Skip processes that can't be accessed
            continue
    #processes.sort(key=lambda x: x['cpu_percent'])
    return processes[:limit]