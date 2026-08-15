from django.contrib import admin

from .models import Booking, Payment, Vehicle, VehicleCategory


@admin.register(VehicleCategory)
class VehicleCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("brand", "model", "vehicle_category", "daily_rate", "maintenance_status", "is_active")
    list_filter = ("vehicle_category", "maintenance_status", "is_active", "fuel_type", "transmission_type")
    search_fields = ("brand", "model", "vehicle_category__name")
    ordering = ("brand", "model")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "vehicle", "start_date", "end_date", "total_cost", "status")
    list_filter = ("status", "start_date", "end_date")
    search_fields = ("user__username", "vehicle__brand", "vehicle__model")
    ordering = ("-created_at",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("booking", "amount", "payment_status", "transaction_reference", "created_at")
    list_filter = ("payment_status", "created_at")
    search_fields = ("transaction_reference", "booking__user__username")
    ordering = ("-created_at",)
