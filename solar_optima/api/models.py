import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    user_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255, blank=True)
    address = models.TextField(blank=True, null=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return self.email

class SolarSystem(models.Model):
    INVERTER_BRAND_CHOICES = [
        ('ENPHASE', 'Enphase'),
        ('SOLAREDGE', 'SolarEdge'),
        ('FRONIUS', 'Fronius'),
    ]

    system_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField('User', on_delete=models.CASCADE)
    inverter_api_key = models.CharField(max_length=255) # Should be encrypted
    inverter_brand = models.CharField(max_length=50, choices=INVERTER_BRAND_CHOICES)
    battery_capacity_kwh = models.FloatField()
    panel_peak_power_kw = models.FloatField()

    def __str__(self):
        return f"Solar System for {self.user.email}"

class SolarTelemetry(models.Model):
    system = models.ForeignKey(SolarSystem, on_delete=models.CASCADE, related_name='telemetry')
    timestamp = models.DateTimeField()
    production_watts = models.IntegerField()
    consumption_watts = models.IntegerField()
    grid_import_watts = models.IntegerField()
    grid_export_watts = models.IntegerField()
    battery_soc_percent = models.FloatField()
    battery_flow_watts = models.IntegerField()

    class Meta:
        unique_together = ('system', 'timestamp')
        ordering = ['-timestamp']

    def __str__(self):
        return f"Telemetry for {self.system.user.email} at {self.timestamp}"

class AIEnergyPlan(models.Model):
    plan_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    system = models.ForeignKey(SolarSystem, on_delete=models.CASCADE, related_name='plans')
    created_at = models.DateTimeField(auto_now_add=True)
    plan_data = models.JSONField()

    def __str__(self):
        return f"Energy Plan for {self.system.user.email} created at {self.created_at}"
