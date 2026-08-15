from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "active_status")
    list_filter = ("active_status",)
    search_fields = ("user__username", "user__email")
    ordering = ("user__username",)
