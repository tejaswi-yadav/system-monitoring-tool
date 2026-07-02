from rest_framework import serializers
from .models import CPUMetrics, MemoryMetrics, DiskMetrics, ProcessMetrics

class CPUMetricsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CPUMetrics
        fields = '__all__'
    
    def validate(self, data):
        """Run model validation"""
        instance = CPUMetrics(**data)
        instance.full_clean()
        return data

class MemoryMetricsSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemoryMetrics
        fields = '__all__'
    
    def validate(self, data):
        """Run model validation"""
        instance = MemoryMetrics(**data)
        instance.full_clean()
        return data

class DiskMetricsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiskMetrics
        fields = '__all__'
    
    def validate(self, data):
        """Run model validation"""
        instance = DiskMetrics(**data)
        instance.full_clean()
        return data

class ProcessMetricsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessMetrics
        fields = '__all__'
    
    def validate(self, data):
        """Run model validation"""
        instance = ProcessMetrics(**data)
        instance.full_clean()
        return data