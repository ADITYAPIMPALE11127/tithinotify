"""
TithiNotify core models. Phase 2 STEP 11: schema only.
Endpoints in STEP 12, auth in STEP 14.
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser

    def __str__(self):
        return self.email


class City(models.Model):
    key = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=64)
    lat = models.FloatField()
    lon = models.FloatField()

    class Meta:
        ordering = ["key"]

    def __str__(self):
        return f"{self.key} ({self.lat}, {self.lon})"


class Preference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,
                                related_name="preference")
    city = models.ForeignKey(City, on_delete=models.PROTECT,
                             related_name="users")
    default_lead_days = models.JSONField(default=list)
    timezone = models.CharField(max_length=32, default="Asia/Kolkata")
    push_enabled = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Preference({self.user.email})"


class Subscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,
                             related_name="subscriptions")
    observance_key = models.CharField(
        max_length=64,
        help_text="Key from rules.yaml observances OR annual_festivals.",
    )
    lead_days = models.JSONField(default=None, null=True, blank=True)
    enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "observance_key")
        ordering = ["observance_key"]

    def __str__(self):
        return f"Sub({self.user.email}, {self.observance_key})"


class SentLog(models.Model):
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE,
                                     related_name="sent_logs")
    occasion_key = models.CharField(max_length=64)
    occasion_date = models.DateField()
    lead_day = models.IntegerField()
    dispatched_at = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=False)
    error = models.TextField(blank=True, default="")

    class Meta:
        unique_together = ("subscription", "occasion_key",
                           "occasion_date", "lead_day")
        indexes = [models.Index(fields=["occasion_date", "lead_day"])]

    def __str__(self):
        return (f"SentLog(sub={self.subscription_id}, "
                f"{self.occasion_key}@{self.occasion_date} T-{self.lead_day})")


class Override(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE,
                             related_name="overrides")
    observance_key = models.CharField(max_length=64)
    date = models.DateField()
    note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("city", "observance_key", "date")

    def __str__(self):
        return f"Override({self.city.key}, {self.observance_key}@{self.date})"