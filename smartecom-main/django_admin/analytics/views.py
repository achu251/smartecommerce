from django.shortcuts import render
from django.db.models import Sum, Count
from django.contrib.admin.views.decorators import staff_member_required
from dashboard.models import Order, Product, User, OrderItem

@staff_member_required
def dashboard_analytics(request):
    total_sales = Order.objects.filter(payment_status='paid').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_orders = Order.objects.count()
    total_users = User.objects.count()

    # Revenue trends (dummy data or simple group by date if needed, we'll do simple for now)
    # Get top selling products
    top_products = OrderItem.objects.values('product_name').annotate(total_qty=Sum('quantity')).order_by('-total_qty')[:5]
    
    # Low stock alerts
    low_stock_products = Product.objects.filter(stock__lt=10).order_by('stock')[:5]

    # Data for charts
    product_names = [p['product_name'] for p in top_products]
    product_qtys = [p['total_qty'] for p in top_products]

    context = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_users': total_users,
        'low_stock_products': low_stock_products,
        'product_names': product_names,
        'product_qtys': product_qtys,
    }
    return render(request, 'analytics/dashboard.html', context)