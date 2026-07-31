from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponse
from django.urls import reverse
import json
import os
from django.conf import settings

from .forms import SignUpForm, CheckoutForm
from .models import Product, Order, OrderItem


# --- home --------------------------------------------------------------

def home(request):
    return render(request, 'home.html')


# --- Cart helpers (session-based) -------------------------------------

def _get_cart(request):
    return request.session.setdefault('cart', {})

def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


# --- Catalog / simple pages -------------------------------------------

def _load_products_from_fixture():
    if Product.objects.exists():
        return

    json_path = os.path.join(settings.BASE_DIR, "products.json")
    with open(json_path, "r") as f:
        fixtures = json.load(f)
    for item in fixtures:
        fields = item.get('fields', {})
        Product.objects.create(
            name=fields.get('name', ''),
            price=fields.get('price') or 0,
            stock=fields.get('stock') or 0,
            image=fields.get('image', ''),
        )


def _get_product(product_id):
    _load_products_from_fixture()
    return get_object_or_404(Product, pk=product_id)


def product_list(request):
    _load_products_from_fixture()
    products = Product.objects.all().order_by('id')
    return render(request, "product_list.html", {"products": products})

def cart(request):
    """
    Show cart contents from session with computed totals.
    (No login required to view the cart.)
    """
    cart_session = _get_cart(request)
    cart_items = []
    total = Decimal('0.00')

    for pid, qty in cart_session.items():
        product = _get_product(pid)
        qty = int(qty)
        if qty < 1:
            qty = 1
        line_total = product.price * qty
        total += line_total
        cart_items.append({
            'product': product,
            'quantity': qty,
            'line_total': line_total,
        })

    return render(request, 'cart.html', {'items': cart_items, 'subtotal': total})

def orders(request):
    # If you later make a real "orders list" page, point this to orders.html
    return render(request, 'order_success.html')


def login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            messages.success(request, 'Login successful.')
            return redirect('MyStore:product_list')
    else:
        form = AuthenticationForm(request)

    return render(request, 'login.html', {'form': form})


def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('MyStore:product_list')

def register(request):
    """
    Register a new user with SignUpForm and log them in on success.
    """
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, "Account created. You're now logged in.")
            return redirect('MyStore:product_list')
    else:
        form = SignUpForm()

    return render(request, 'register.html', {'form': form})


# --- CART ACTIONS -----------------------------------------------------

def add_to_cart(request, product_id):
    """Add a product to the cart (accepts GET for simplicity)."""
    product = _get_product(product_id)
    cart = _get_cart(request)
    pid = str(product.id)

    qty = request.POST.get('quantity') or request.GET.get('quantity') or 1
    try:
        qty = int(qty)
    except ValueError:
        qty = 1
    if qty < 1:
        qty = 1

    current = int(cart.get(pid, 0))
    new_qty = current + qty

    if new_qty > product.stock:
        new_qty = product.stock
        messages.warning(request, 'Quantity adjusted to available stock.')

    cart[pid] = new_qty
    _save_cart(request, cart)

    messages.success(request, f'Added {product.name} to cart.')
    return redirect('MyStore:cart')


def remove_from_cart(request, product_id):
    """Remove a product from the cart."""
    product = _get_product(product_id)
    cart = _get_cart(request)
    pid = str(product.id)

    if pid in cart:
        del cart[pid]
        _save_cart(request, cart)
        messages.success(request, f'Removed {product.name} from cart.')
    else:
        messages.warning(request, 'Product not found in cart.')

    return redirect('MyStore:cart')


def update_cart(request, product_id):
    """
    Update quantity for a product already in the cart (POST only).
    Expects field name 'quantity'.
    """
    if request.method != 'POST':
        return redirect('MyStore:cart')

    product = _get_product(product_id)
    cart = _get_cart(request)
    pid = str(product.id)

    qty = request.POST.get('quantity', '1')
    try:
        qty = int(qty)
    except ValueError:
        qty = 1

    if qty < 1:
        cart.pop(pid, None)
        messages.info(request, f'{product.name} removed from cart.')
    else:
        if qty > product.stock:
            qty = product.stock
            messages.warning(request, 'Quantity adjusted to available stock.')
        cart[pid] = qty

    _save_cart(request, cart)
    return redirect('MyStore:cart')


def clear_cart(request):
    """Empty the entire cart."""
    _save_cart(request, {})
    messages.info(request, 'Cart cleared.')
    return redirect('MyStore:cart')


# --- Checkout / Orders ------------------------------------------------

@login_required(login_url='MyStore:login')
def checkout(request):
    """Checkout process with order creation."""
    cart = _get_cart(request)
    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect('MyStore:product_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                full_name=form.cleaned_data['full_name'],
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
                city=form.cleaned_data['city'],
                total_amount=Decimal('0.00'),
            )
            total = Decimal('0.00')
            for pid, qty in cart.items():
                product = _get_product(pid)
                qty = int(qty)
                if qty < 1:
                    continue
                if qty > product.stock:
                    qty = product.stock
                line_total = product.price * qty
                total += line_total
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=qty,
                    price_at_purchase=product.price,
                )
                product.stock -= qty
                product.save()

            order.total_amount = total
            order.save()

            # clear cart
            _save_cart(request, {})
            messages.success(request, "Order placed successfully!")
            return redirect('MyStore:order_success')
    else:
        form = CheckoutForm()

    return render(request, 'checkout.html', {'form': form})


@login_required(login_url='MyStore:login')
def order_success(request):
    return render(request, 'order_success.html')
