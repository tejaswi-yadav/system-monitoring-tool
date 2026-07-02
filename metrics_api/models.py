from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError


class CPUMetrics(models.Model):
    """Model for CPU metrics data"""
    timestamp = models.FloatField(validators=[MinValueValidator(0)])
    cpu_usage = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(1000)],
        help_text="CPU usage percentage (0-1000, allows for multi-core systems)"
    )

    class Meta:
        db_table = 'cpu_metrics'
        ordering = ['-timestamp']

    def clean(self):
        """Additional validation"""
        if self.cpu_usage < 0:
            raise ValidationError({'cpu_usage': 'CPU usage cannot be negative'})
        if self.timestamp < 0:
            raise ValidationError({'timestamp': 'Timestamp cannot be negative'})

    def __str__(self):
        return f"CPU Metrics - {self.timestamp} - {self.cpu_usage}%"


class MemoryMetrics(models.Model):
    """Model for memory metrics data"""
    timestamp = models.FloatField(validators=[MinValueValidator(0)])
    total_memory = models.BigIntegerField(validators=[MinValueValidator(0)])
    used_memory = models.BigIntegerField(validators=[MinValueValidator(0)])
    available_memory = models.BigIntegerField(validators=[MinValueValidator(0)])
    memory_percent = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Memory usage percentage (0-100)"
    )

    class Meta:
        db_table = 'memory_metrics'
        ordering = ['-timestamp']

    def clean(self):
        """Additional validation"""
        if self.used_memory > self.total_memory:
            raise ValidationError({
                'used_memory': 'Used memory cannot exceed total memory'
            })
        if self.available_memory > self.total_memory:
            raise ValidationError({
                'available_memory': 'Available memory cannot exceed total memory'
            })
        if self.used_memory + self.available_memory > self.total_memory * 1.1:
            # Allow 10% tolerance for system overhead
            raise ValidationError({
                'used_memory': 'Used + available memory should not significantly exceed total memory'
            })
        if self.timestamp < 0:
            raise ValidationError({'timestamp': 'Timestamp cannot be negative'})

    def __str__(self):
        return f"Memory Metrics - {self.timestamp} - {self.memory_percent}%"


class DiskMetrics(models.Model):
    """Model for disk metrics data"""
    timestamp = models.FloatField(validators=[MinValueValidator(0)])
    drive_letter = models.CharField(max_length=255)
    total_space = models.BigIntegerField(validators=[MinValueValidator(0)])
    used_space = models.BigIntegerField(validators=[MinValueValidator(0)])
    free_space = models.BigIntegerField(validators=[MinValueValidator(0)])
    usage_percent = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Disk usage percentage (0-100)"
    )

    class Meta:
        db_table = 'disk_metrics'
        ordering = ['-timestamp']

    def clean(self):
        """Additional validation"""
        if self.used_space > self.total_space:
            raise ValidationError({
                'used_space': 'Used space cannot exceed total space'
            })
        if self.free_space > self.total_space:
            raise ValidationError({
                'free_space': 'Free space cannot exceed total space'
            })
        if abs((self.used_space + self.free_space) - self.total_space) > self.total_space * 0.01:
            # Allow 1% tolerance for filesystem overhead
            raise ValidationError({
                'used_space': 'Used + free space should approximately equal total space'
            })
        if self.timestamp < 0:
            raise ValidationError({'timestamp': 'Timestamp cannot be negative'})

    def __str__(self):
        return f"Disk Metrics - {self.drive_letter} - {self.usage_percent}%"


class ProcessMetrics(models.Model):
    """Model for process metrics data"""
    timestamp = models.FloatField(validators=[MinValueValidator(0)])
    process_id = models.IntegerField(validators=[MinValueValidator(1)])
    process_name = models.CharField(max_length=255)
    cpu_usage = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="CPU usage percentage (0-100)"
    )
    memory_usage = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Memory usage percentage (0-100)"
    )
    runtime_seconds = models.FloatField(validators=[MinValueValidator(0)])
    user_name = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'process_metrics'
        ordering = ['-timestamp']

    def clean(self):
        """Additional validation"""
        if self.process_id < 1:
            raise ValidationError({
                'process_id': 'Process ID must be a positive integer'
            })
        if self.timestamp < 0:
            raise ValidationError({'timestamp': 'Timestamp cannot be negative'})
        if self.runtime_seconds < 0:
            raise ValidationError({
                'runtime_seconds': 'Runtime cannot be negative'
            })

    def __str__(self):
        return f"Process - {self.process_name} (PID: {self.process_id})"
