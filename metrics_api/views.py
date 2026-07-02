from rest_framework import viewsets, filters
from .models import CPUMetrics, MemoryMetrics, DiskMetrics, ProcessMetrics
from .serializers import (
    CPUMetricsSerializer,
    MemoryMetricsSerializer,
    DiskMetricsSerializer,
    ProcessMetricsSerializer
)

class CPUMetricsViewSet(viewsets.ModelViewSet):
    """
    ViewSet for CPU metrics with filtering, searching, and ordering.
    
    Filter by: cpu_usage, timestamp
    Order by: timestamp, cpu_usage
    """
    queryset = CPUMetrics.objects.all().order_by('-timestamp')
    serializer_class = CPUMetricsSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = []
    ordering_fields = ['timestamp', 'cpu_usage']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """Add custom filtering"""
        queryset = CPUMetrics.objects.all()
        cpu_usage = self.request.query_params.get('cpu_usage', None)
        timestamp = self.request.query_params.get('timestamp', None)
        
        if cpu_usage is not None:
            try:
                queryset = queryset.filter(cpu_usage=float(cpu_usage))
            except ValueError:
                pass
        
        if timestamp is not None:
            try:
                queryset = queryset.filter(timestamp=float(timestamp))
            except ValueError:
                pass
        
        return queryset.order_by('-timestamp')

class MemoryMetricsViewSet(viewsets.ModelViewSet):
    """
    ViewSet for memory metrics with filtering, searching, and ordering.
    
    Filter by: memory_percent, timestamp, total_memory, used_memory, available_memory
    Order by: timestamp, memory_percent, total_memory, used_memory
    """
    queryset = MemoryMetrics.objects.all().order_by('-timestamp')
    serializer_class = MemoryMetricsSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = []
    ordering_fields = ['timestamp', 'memory_percent', 'total_memory', 'used_memory']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """Add custom filtering"""
        queryset = MemoryMetrics.objects.all()
        memory_percent = self.request.query_params.get('memory_percent', None)
        timestamp = self.request.query_params.get('timestamp', None)
        total_memory = self.request.query_params.get('total_memory', None)
        used_memory = self.request.query_params.get('used_memory', None)
        
        if memory_percent is not None:
            try:
                queryset = queryset.filter(memory_percent=float(memory_percent))
            except ValueError:
                pass
        
        if timestamp is not None:
            try:
                queryset = queryset.filter(timestamp=float(timestamp))
            except ValueError:
                pass
        
        if total_memory is not None:
            try:
                queryset = queryset.filter(total_memory=int(total_memory))
            except ValueError:
                pass
        
        if used_memory is not None:
            try:
                queryset = queryset.filter(used_memory=int(used_memory))
            except ValueError:
                pass
        
        return queryset.order_by('-timestamp')

class DiskMetricsViewSet(viewsets.ModelViewSet):
    """
    ViewSet for disk metrics with filtering, searching, and ordering.
    
    Filter by: drive_letter, usage_percent, timestamp, total_space, used_space, free_space
    Search by: drive_letter
    Order by: timestamp, usage_percent, drive_letter, total_space
    """
    queryset = DiskMetrics.objects.all().order_by('-timestamp')
    serializer_class = DiskMetricsSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['drive_letter']
    ordering_fields = ['timestamp', 'usage_percent', 'drive_letter', 'total_space']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """Add custom filtering"""
        queryset = DiskMetrics.objects.all()
        drive_letter = self.request.query_params.get('drive_letter', None)
        usage_percent = self.request.query_params.get('usage_percent', None)
        timestamp = self.request.query_params.get('timestamp', None)
        
        if drive_letter is not None:
            queryset = queryset.filter(drive_letter__icontains=drive_letter)
        
        if usage_percent is not None:
            try:
                queryset = queryset.filter(usage_percent=float(usage_percent))
            except ValueError:
                pass
        
        if timestamp is not None:
            try:
                queryset = queryset.filter(timestamp=float(timestamp))
            except ValueError:
                pass
        
        return queryset.order_by('-timestamp')

class ProcessMetricsViewSet(viewsets.ModelViewSet):
    """
    ViewSet for process metrics with filtering, searching, and ordering.
    
    Filter by: process_id, process_name, cpu_usage, memory_usage, user_name, timestamp
    Search by: process_name, user_name
    Order by: timestamp, process_id, cpu_usage, memory_usage, runtime_seconds
    """
    queryset = ProcessMetrics.objects.all().order_by('-timestamp')
    serializer_class = ProcessMetricsSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['process_name', 'user_name']
    ordering_fields = ['timestamp', 'process_id', 'cpu_usage', 'memory_usage', 'runtime_seconds']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """Add custom filtering"""
        queryset = ProcessMetrics.objects.all()
        process_id = self.request.query_params.get('process_id', None)
        process_name = self.request.query_params.get('process_name', None)
        cpu_usage = self.request.query_params.get('cpu_usage', None)
        memory_usage = self.request.query_params.get('memory_usage', None)
        user_name = self.request.query_params.get('user_name', None)
        
        if process_id is not None:
            try:
                queryset = queryset.filter(process_id=int(process_id))
            except ValueError:
                pass
        
        if process_name is not None:
            queryset = queryset.filter(process_name__icontains=process_name)
        
        if cpu_usage is not None:
            try:
                queryset = queryset.filter(cpu_usage=float(cpu_usage))
            except ValueError:
                pass
        
        if memory_usage is not None:
            try:
                queryset = queryset.filter(memory_usage=float(memory_usage))
            except ValueError:
                pass
        
        if user_name is not None:
            queryset = queryset.filter(user_name__icontains=user_name)
        
        return queryset.order_by('-timestamp')
