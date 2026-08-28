from django.contrib import admin
from .models import User, Product, Order, OrderItem, Payment
import csv
from django.http import HttpResponse

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False

# Export Action CSV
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

# Export Action PDF
def export_as_pdf(modeladmin, request, queryset):
    if not HAS_REPORTLAB:
        return HttpResponse("ReportLab is not installed. Please run: pip install reportlab", status=500)
        
    meta = modeladmin.model._meta
    field_names = [field.name for field in meta.fields]

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename={meta}.pdf'

    p = canvas.Canvas(response, pagesize=letter)
    y = 750
    p.drawString(50, y, f"Data Export: {meta.verbose_name_plural.capitalize()}")
    y -= 30
    
    for obj in queryset:
        row_str = " | ".join([str(getattr(obj, field)) for field in field_names])
        # Simple text truncation to prevent running off the edge of the PDF
        p.drawString(50, y, row_str[:110])
        y -= 20
        if y < 50:
            p.showPage()
            y = 750
            
    p.showPage()
    p.save()
    return response

export_as_pdf.short_description = "Export Selected to PDF"

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'role', 'created_at')
    list_filter = ('role',)
    search_fields = ('name', 'email')
    actions = [export_as_csv, export_as_pdf]

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'stock', 'popularity')
    list_filter = ('category',)
    search_fields = ('name', 'description')
    actions = [export_as_csv, export_as_pdf]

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
    actions = [export_as_csv, export_as_pdf]

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'amount', 'payment_method', 'status', 'transaction_id', 'timestamp')
    list_filter = ('payment_method', 'status')
    search_fields = ('transaction_id', 'order__user__name')
    actions = [export_as_csv, export_as_pdf]
