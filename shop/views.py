from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Category, Product, Order, OrderItem
from .cart import Cart
from .forms import CheckoutForm

def home(request):
    categories = Category.objects.all()
    products = Product.objects.filter(available=True)[:8]
    return render(request, 'shop/home.html', {'categories': categories, 'products': products})

def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True)
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    return render(request, 'shop/product_list.html', {
        'category': category,
        'categories': categories,
        'products': products,
    })

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    return render(request, 'shop/product_detail.html', {'product': product})

def cart_add(request, product_id):
    cart = Cart(request)
    cart.add(product_id=product_id, quantity=1)
    messages.success(request, 'Added to cart.')
    return redirect('shop:cart_detail')

def cart_remove(request, product_id):
    cart = Cart(request)
    cart.remove(product_id=product_id)
    messages.info(request, 'Removed from cart.')
    return redirect('shop:cart_detail')

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'shop/cart.html', {'cart_obj': cart})

def cart_increase(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = Cart(request)
    cart.add(product.id, quantity=1)   # ensure add handles quantity param
    return redirect('shop:cart_detail')

def cart_decrease(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = Cart(request)
    cart.add(product.id, quantity=-1)  # reduce quantity
    # if your cart.add doesn't accept negative, use cart.update or cart.remove logic
    return redirect('shop:cart_detail')
@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, 'Your cart is empty.')
        return redirect('shop:product_list')
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                full_name=form.cleaned_data['full_name'],
                address=form.cleaned_data['address'],
                city=form.cleaned_data['city'],
                phone=form.cleaned_data['phone'],
                total=cart.get_total_price(),
            )
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    quantity=item['quantity'],
                    price=item['price'],
                )
            cart.clear()
            messages.success(request, 'Order placed successfully!')
            return redirect('shop:orders')
    else:
        form = CheckoutForm()
    return render(request, 'shop/checkout.html', {'cart_obj': cart, 'form': form})

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/orders.html', {'orders': orders})
