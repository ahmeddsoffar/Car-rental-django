import django_filters

from .models import Vehicle


class VehicleFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name="daily_rate", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="daily_rate", lookup_expr="lte")
    category = django_filters.CharFilter(field_name="vehicle_category__slug")

    class Meta:
        model = Vehicle
        fields = [
            "category",
            "transmission_type",
            "fuel_type",
            "maintenance_status",
            "is_active",
        ]