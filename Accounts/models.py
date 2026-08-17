from django.db import models

from django.conf import settings
from django.utils import timezone
from datetime import timedelta

class UserProfile(models.Model):

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='User_profile') 
    active_status = models.BooleanField(default=True)

    def __str__(self): 
        return f"{self.user.username} profile"


class PasswordResetCode(models.Model):
    LIFETIME = timedelta(minutes=1)

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reset_codes')
    code = models.CharField(max_length=6)
    is_valid = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.user.username} reset code ({'valid' if self.is_valid else 'dead'})"

    def is_expired(self):
        return timezone.now() > self.created_at + self.LIFETIME

    def invalidate(self):  ## burn a single code without losing the audit row
        if self.is_valid:
            self.is_valid = False
            self.save(update_fields=["is_valid"])

    @classmethod
    def expire_stale(cls):  ## age out codes nobody touched, so is_valid alone tells the truth
        cutoff = timezone.now() - cls.LIFETIME
        return cls.objects.filter(is_valid=True, created_at__lt=cutoff).update(is_valid=False)