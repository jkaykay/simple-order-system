from users import views as user_views  # Import users views
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .models import Item, Order
import uuid
from itertools import groupby
from operator import attrgetter
from django.http import JsonResponse
from django.template.loader import render_to_string


# Call the index view from users
def index(request):
    return user_views.index(request)

# Call the login view from users
def pin_login_view(request):
    return user_views.pin_login_view(request)


# Call the logout view from users
def logout_view(request):
    return user_views.logout_view(request)

@login_required
def menu_view(request):
    # Filter items by type
    mains = Item.objects.filter(type=1)  # Type 1: Mains
    sides = Item.objects.filter(type=2)  # Type 2: Sides
    drinks = Item.objects.filter(type=3)  # Type 3: Drinks
    desserts = Item.objects.filter(type=4)  # Type 4: Desserts

    # Pass items to the template
    return render(request, 'orders/menu.html', {
        'mains': mains,
        'sides': sides,
        'drinks': drinks,
        'desserts': desserts,
    })

@login_required
def order_confirmation(request):
    if request.method == 'POST':
        order_items = {}
        for key, value in request.POST.items():
            if key.startswith('counter') and int(value) > 0:
                counter_index = key.replace('counter', '')
                item_id = request.POST.get(f'item_id_{counter_index}')
                if item_id:
                    order_items[item_id] = int(value)

        if not order_items:
            messages.error(request, 'Please select at least one item.')
            return redirect('menu')

        # Store order_items in session
        request.session['order_items'] = order_items

        # Fetch items for display
        items = [
            {'item': Item.objects.get(id=item_id), 'count': count}
            for item_id, count in order_items.items()
        ]
        return render(request, 'orders/order_confirm.html', {'items': items})

    return redirect('menu')

@login_required
def submit_order(request):
    if request.method == 'POST':
        table = request.POST.get('table')
        if not table:
            messages.error(request, 'Please enter a table number.')
            return redirect('order_confirmation')

        order_items = request.session.get('order_items', {})
        if not order_items:
            messages.error(request, 'No items in order.')
            return redirect('menu')

        try:
            order_group_id = uuid.uuid4()
            
            for item_id, quantity in order_items.items():
                item = Item.objects.get(id=item_id)
                # Get notes for this specific item
                notes = request.POST.get(f'notes-{item_id}', '')
                
                Order.objects.create(
                    username=request.user,
                    itemid=item,
                    count=quantity,
                    table=int(table),
                    notes=notes,
                    status=False,
                    order_group=order_group_id
                )

            del request.session['order_items']
            messages.success(request, 'Order submitted successfully!')
            return redirect('user_orders')

        except Exception as e:
            messages.error(request, f'Error creating order: {str(e)}')
            return redirect('menu')

    return redirect('menu')


@login_required
def user_orders(request):
    # Fetch all orders for the logged-in user
    orders = Order.objects.filter(username=request.user).order_by('created_at')

    # Group orders by order_group
    grouped_orders = []
    for order_group, group in groupby(orders, key=attrgetter('order_group')):
        group_list = list(group)
        all_completed = all(order.status for order in group_list)  # Check if all items are completed
        grouped_orders.append({
            'order_group': order_group,
            'orders': group_list,
            'all_completed': all_completed,
        })

    return render(request, 'orders/user_orders.html', {'grouped_orders': grouped_orders})

@login_required
def delete_order_group(request, order_group):
    if request.method == 'POST':
        # Delete all orders with the specified order_group that belong to the current user
        Order.objects.filter(order_group=order_group, username=request.user).delete()
        messages.success(request, 'Order group deleted successfully.')
    return redirect('user_orders')



@staff_member_required
def manage_orders(request):
    orders = Order.objects.all().order_by('created_at')
    organized_orders = {
        'mains': orders.filter(itemid__type=1),
        'sides': orders.filter(itemid__type=2),
        'drinks': orders.filter(itemid__type=3),
        'desserts': orders.filter(itemid__type=4)
    }
    total_order_groups = Order.objects.values('order_group').distinct().count()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # Use RequestContext for AJAX responses
        html = render_to_string('orders/manage_orders_content.html', {
            'organized_orders': organized_orders
        }, request=request)  # Add request parameter here
        return JsonResponse({'html': html, 'total_order_groups': total_order_groups})

    return render(request, 'orders/manage_orders.html', {
        'organized_orders': organized_orders,
        'total_order_groups': total_order_groups
    })

@staff_member_required
def toggle_order_status(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        order.status = not order.status
        order.save()
    return redirect('manage_orders')

@login_required
def edit_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, username=request.user)
    if request.method == 'POST':
        order.count = request.POST.get('count', order.count)
        order.notes = request.POST.get('notes', order.notes)
        order.save()
        messages.success(request, 'Order updated successfully.')
        return redirect('user_orders')
    return render(request, 'orders/edit_order.html', {'order': order})

@staff_member_required
def bossmanhome(request):
    return render(request, 'admin/bossman-home.html')