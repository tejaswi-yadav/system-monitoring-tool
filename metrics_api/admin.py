from django.contrib import admin
from .models import CPUMetrics, MemoryMetrics, DiskMetrics, ProcessMetrics

# Register your models here.
admin.site.register(CPUMetrics)
admin.site.register(MemoryMetrics)
admin.site.register(DiskMetrics)
admin.site.register(ProcessMetrics)
