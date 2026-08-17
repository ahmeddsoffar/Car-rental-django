from django.contrib import admin

from .models import UserProfile, PasswordResetCode


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "active_status")
    list_filter = ("active_status",)
    search_fields = ("user__username", "user__email")
    ordering = ("user__username",)


@admin.register(PasswordResetCode)
class PasswordResetCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "code", "is_valid", "created_at")
    list_filter = ("is_valid", "created_at")
    search_fields = ("user__username", "user__email", "code")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)
    actions = ("invalidate_codes",)

    def get_queryset(self, request):  ## sweep timed-out codes first so is_valid is accurate on screen
        PasswordResetCode.expire_stale()
        return super().get_queryset(request)

    @admin.action(description="Invalidate selected reset codes")
    def invalidate_codes(self, request, queryset):
        updated = queryset.filter(is_valid=True).update(is_valid=False)
        self.message_user(request, f"{updated} reset code(s) invalidated.")
