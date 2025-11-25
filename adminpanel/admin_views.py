from datetime import timedelta, date
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from shop.models import Category, Order, Product


# -----------------------------------------
# ADMIN ACCESS DECORATOR
# -----------------------------------------
def admin_required(view_func):
    @login_required
    def _wrapped(request, *args, **kwargs):
        role = getattr(request.user, "role", None)

        # Staff allowed views
        staff_allowed = [
            "adminpanel:dashboard",
            "adminpanel:orders",
            "adminpanel:order_detail",
        ]

        # If admin → full access
        if role == "admin":
            return view_func(request, *args, **kwargs)

        # If staff → partial access
        if role == "staff":
            if request.resolver_match.view_name in staff_allowed:
                return view_func(request, *args, **kwargs)
            messages.error(request, "You are not allowed to access this section.")
            return redirect("adminpanel:dashboard")

        # If customer → no access
        messages.error(request, "You are not allowed to access the admin panel.")
        return redirect("shop:home")

    return _wrapped



# -----------------------------------------
# DASHBOARD
# -----------------------------------------
@admin_required
def dashboard(request):
    now = timezone.now()
    today = now.date()
    last_7_days = now - timedelta(days=7)
    first_day_of_month = date(today.year, today.month, 1)

    total_products = Product.objects.count()
    total_categories = Category.objects.count()
    total_orders = Order.objects.count()
    total_customers = User.objects.filter(role="customer").count()

    revenue_total = (
        Order.objects.exclude(status="cancelled").aggregate(s=Sum("total"))["s"]
        or Decimal("0.00")
    )
    revenue_month = (
        Order.objects.filter(created_at__gte=first_day_of_month)
        .exclude(status="cancelled")
        .aggregate(s=Sum("total"))["s"]
        or Decimal("0.00")
    )

    orders_today = Order.objects.filter(created_at__date=today).count()
    orders_pending = Order.objects.filter(status="pending").count()

    sales_qs = (
        Order.objects.filter(created_at__gte=last_7_days)
        .exclude(status="cancelled")
        .extra({"day": "date(created_at)"})
        .values("day")
        .annotate(total=Sum("total"), count=Count("id"))
        .order_by("day")
    )

    chart_labels = [d["day"].strftime("%d %b") for d in sales_qs]
    chart_values = [float(d["total"]) for d in sales_qs]

    recent_orders = Order.objects.select_related("user").order_by("-created_at")[:5]

    context = {
        "total_products": total_products,
        "total_categories": total_categories,
        "total_orders": total_orders,
        "total_customers": total_customers,
        "revenue_total": revenue_total,
        "revenue_month": revenue_month,
        "orders_today": orders_today,
        "orders_pending": orders_pending,
        "chart_labels": chart_labels,
        "chart_values": chart_values,
        "recent_orders": recent_orders,
    }
    return render(request, "adminpanel/dashboard.html", context)


# -----------------------------------------
# PRODUCTS
# -----------------------------------------
@admin_required
def product_list(request):
    products = Product.objects.select_related("category").order_by("name")
    return render(request, "adminpanel/products.html", {"products": products})


@admin_required
def product_create(request):
    categories = Category.objects.all()

    if request.method == "POST":
        name = request.POST.get("name")
        slug = request.POST.get("slug")
        price = request.POST.get("price")
        stock = request.POST.get("stock")
        description = request.POST.get("description")
        category_id = request.POST.get("category")
        available = True if request.POST.get("available") == "on" else False

        # ⭐ Save uploaded image
        image = request.FILES.get("image")

        Product.objects.create(
            name=name,
            slug=slug,
            price=price,
            stock=stock,
            description=description,
            category_id=category_id,
            available=available,
            image=image,
        )

        messages.success(request, "Product created successfully.")
        return redirect("adminpanel:products")

    return render(
        request,
        "adminpanel/product_form.html",
        {"categories": categories, "product": None},
    )


@admin_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()

    if request.method == "POST":
        product.name = request.POST.get("name")
        product.slug = request.POST.get("slug")
        product.price = request.POST.get("price") or product.price
        product.stock = request.POST.get("stock") or product.stock
        product.description = request.POST.get("description", "")
        product.category_id = request.POST.get("category")
        product.available = True if request.POST.get("available") == "on" else False

        # ⭐ Update image only if a new one was selected
        image = request.FILES.get("image")
        if image:
            product.image = image

        product.save()
        messages.success(request, "Product updated successfully.")
        return redirect("adminpanel:products")

    return render(
        request,
        "adminpanel/product_form.html",
        {"categories": categories, "product": product},
    )


@admin_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("adminpanel:products")

    return render(
        request,
        "adminpanel/confirm_delete.html",
        {"object": product, "type": "Product"},
    )


# -----------------------------------------
# CATEGORIES
# -----------------------------------------
@admin_required
def category_list(request):
    categories = Category.objects.order_by("name")
    return render(request, "adminpanel/categories.html", {"categories": categories})


@admin_required
def category_create(request):
    if request.method == "POST":
        name = request.POST.get("name")
        slug = request.POST.get("slug")

        Category.objects.create(name=name, slug=slug)
        messages.success(request, "Category added successfully.")
        return redirect("adminpanel:categories")

    return render(request, "adminpanel/category_form.html", {"category": None})


@admin_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.method == "POST":
        category.name = request.POST.get("name")
        category.slug = request.POST.get("slug")
        category.save()
        messages.success(request, "Category updated successfully.")
        return redirect("adminpanel:categories")

    return render(request, "adminpanel/category_form.html", {"category": category})


@admin_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.method == "POST":
        category.delete()
        messages.success(request, "Category deleted.")
        return redirect("adminpanel:categories")

    return render(
        request,
        "adminpanel/confirm_delete.html",
        {"object": category, "type": "Category"},
    )


# -----------------------------------------
# ORDERS
# -----------------------------------------
@admin_required
def order_list(request):
    status = request.GET.get("status")
    orders = Order.objects.select_related("user").order_by("-created_at")

    if status:
        orders = orders.filter(status=status)

    return render(request, "adminpanel/orders.html", {"orders": orders, "status": status})


@admin_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related("user"), pk=pk)
    return render(request, "adminpanel/order_detail.html", {"order": order})


@admin_required
def order_update_status(request, pk):
    order = get_object_or_404(Order, pk=pk)

    if request.method == "POST":
        new_status = request.POST.get("status")
        valid_statuses = [choice[0] for choice in getattr(Order, "STATUS_CHOICES", [])]

        if new_status in valid_statuses:
            order.status = new_status
            order.save()
            messages.success(request, "Order status updated.")
        else:
            messages.error(request, "Invalid status.")

        return redirect("adminpanel:order_detail", pk=pk)

    return render(request, "adminpanel/order_status_form.html", {"order": order})


@admin_required
def order_assign_delivery(request, pk):
    order = get_object_or_404(Order, pk=pk)
    delivery_users = User.objects.filter(role="delivery")

    if request.method == "POST":
        delivery_id = request.POST.get("delivery_staff")
        order.delivery_staff_id = delivery_id or None
        order.save()
        messages.success(request, "Delivery staff assigned.")
        return redirect("adminpanel:order_detail", pk=pk)

    return render(
        request,
        "adminpanel/order_assign.html",
        {"order": order, "delivery_users": delivery_users},
    )


# -----------------------------------------
# CUSTOMERS & STAFF
# -----------------------------------------
@admin_required
def customer_list(request):
    customers = User.objects.filter(role="customer").order_by("username")
    return render(request, "adminpanel/customers.html", {"customers": customers})


@admin_required
def staff_list(request):
    staff = User.objects.filter(role__in=["admin", "staff"]).order_by("username")
    return render(request, "adminpanel/staff.html", {"staff": staff})


# -----------------------------------------
# REPORTS
# -----------------------------------------
@admin_required
def reports(request):
    now = timezone.now()
    last_30 = now - timedelta(days=30)

    orders_30 = (
        Order.objects.filter(created_at__gte=last_30)
        .exclude(status="cancelled")
        .order_by("-created_at")
    )

    revenue_by_day = (
        orders_30.extra({"day": "date(created_at)"})
        .values("day")
        .annotate(total=Sum("total"), count=Count("id"))
        .order_by("day")
    )

    revenue_by_status = (
        orders_30.values("status")
        .annotate(total=Sum("total"), count=Count("id"))
        .order_by("status")
    )

    context = {
        "orders_30": orders_30[:50],
        "revenue_by_day": revenue_by_day,
        "revenue_by_status": revenue_by_status,
    }

    return render(request, "adminpanel/reports.html", context)
