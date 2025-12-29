from django.contrib import admin
from .models import Item, Order
from .forms import DietaryInfoField
from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class ItemAdminForm(forms.ModelForm):
    dietary_info = forms.MultipleChoiceField(
        choices=Item.DIETARY_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple
    )

    class Meta:
        model = Item
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial['dietary_info'] = self.instance.get_dietary_info()

    def clean_dietary_info(self):
        values = self.cleaned_data['dietary_info']
        if not values:
            return 'none'
        if 'none' in values and len(values) > 1:
            raise ValidationError("Cannot select 'No Dietary Info' with other options")
        return ','.join(values)

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    form = ItemAdminForm
    list_display = ('name', 'type', 'price', 'get_dietary_info_display')
    list_filter = ('type',)
    search_fields = ('name',)
    ordering = ('type', 'name')

    def get_dietary_info_display(self, obj):
        choices_dict = dict(Item.DIETARY_CHOICES)
        values = obj.get_dietary_info()
        return ', '.join(choices_dict.get(x, x) for x in values)
    get_dietary_info_display.short_description = 'Dietary Information'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin interface for managing orders."""
    list_display = ('order_group', 'username', 'itemid', 'count', 'table', 'status', 'created_at', 'notes')  # Display order_group
    list_filter = ('status', 'created_at', 'table', 'order_group')  # Add filter for order_group
    search_fields = ('username__username', 'itemid__name', 'order_group')  # Enable search by order_group
    ordering = ('-created_at',)  # Order by most recent orders first
    readonly_fields = ('created_at', 'order_group')  # Make created_at and order_group read-only
    actions = ['mark_as_completed', 'mark_as_pending']  # Add custom actions for bulk updates

    def mark_as_completed(self, request, queryset):
        """Custom admin action to mark selected orders as completed."""
        updated = queryset.update(status=True)
        self.message_user(request, f"{updated} order(s) marked as completed.")
    mark_as_completed.short_description = "Mark selected orders as completed"

    def mark_as_pending(self, request, queryset):
        """Custom admin action to mark selected orders as pending."""
        updated = queryset.update(status=False)
        self.message_user(request, f"{updated} order(s) marked as pending.")
    mark_as_pending.short_description = "Mark selected orders as pending"