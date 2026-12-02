from django.db import models


class UnemploymentHistory(models.Model):
    period = models.CharField(max_length=50, unique=True)
    rate = models.FloatField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.period}: {self.rate}%"


class Task(models.Model):
    STATUS_CHOICES = [
        ("pendiente", "Pendiente"),
        ("completada", "Completada"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pendiente")
    category = models.CharField(max_length=100, default="General ENE")
    trend_direction = models.CharField(max_length=30, default="estable")
    projected_rate = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.status}] {self.title}"


class ValidationLog(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_valid = models.BooleanField()
    word_count = models.PositiveIntegerField(default=0)
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
