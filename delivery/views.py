from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from shop.models import Order

def delivery_required(view):
    @login_required
    def _wrapped(request, *args, **kwargs):
        if getattr(request.user, 'is_delivery_staff', lambda: False)():
            return view(request, *args, **kwargs)
        messages.error(request, 'You are not delivery staff.')
        return redirect('shop:home')
    return _wrapped

@delivery_required
def my_orders(request):
    orders = Order.objects.filter(delivery_staff=request.user).order_by('-created_at')
    return render(request, 'delivery/orders.html', {'orders': orders})

@delivery_required
def mark_delivered(request, pk):
    order = get_object_or_404(Order, pk=pk, delivery_staff=request.user)
    order.status = 'delivered'
    order.save()
    messages.success(request, 'Order marked as delivered.')
    return redirect('delivery:orders')
