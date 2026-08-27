from django.contrib import admin
from .models import User, Product, Order, OrderItem, Payment
import csv
from django.http import HttpResponse

# Export Action
def export_as_csv(modeladmin, request, queryset):
    meta = modeladmin.model._meta
    field_names = [field.name for field in meta.fields]

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename={meta}.csv'
    writer = csv.writer(response)

    writer.writerow(field_names)
    for obj in queryset:
        row = writer.writerow([getattr(obj, field) for field in field_names])
    return response

export_as_csv.short_description = "Export Selected to CSV"

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'role', 'created_at')
    list_filter = ('role',)
    search_fields = ('name', 'email')
    actions = [export_as_csv]

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'stock', 'popularity')
    list_filter = ('category',)
    search_fields = ('name', 'description')
    actions = [export_as_csv]

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product_name', 'price', 'quantity', 'subtotal')
    can_delete = False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_amount', 'order_status', 'payment_status', 'created_at')
    list_filter = ('order_status', 'payment_status')
    search_fields = ('user__name', 'user__email')
    inlines = [OrderItemInline]
    actions = [export_as_csv]

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'amount', 'payment_method', 'status', 'transaction_id', 'timestamp')
    list_filter = ('payment_method', 'status')
    search_fields = ('transaction_id', 'order__user__name')
    actions = [export_as_csv]
