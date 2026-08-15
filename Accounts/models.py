from django.db import models

from django.conf import settings

class UserProfile(models.Model):

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='User_profile') 
    active_status = models.BooleanField(default=True)


    def __str__(self): 
        return f"{self.user.username} profile"
