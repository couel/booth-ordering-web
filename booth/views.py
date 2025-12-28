from django.shortcuts import render, redirect
from .booth_logic import (
    system, getAllProducts,
    addProductToCustomerCart, getCartDetails,
    createOrdersFromCartByBooth, Customer,
    getOrderDetails, getCustomerOrders,
    getAllBoothOwners, getOwnerByID,
    getOwnerProducts, getOwnerOrders,
    calculateOwnerTotalSales, updateProductStock, 
    updateProductPrice, addNewProductForOwner, 
    setOrderStatus, getOrderBoothName, 
    removeOrderFromQueue, getBoothQueue, 
    getOwnerBoothName, deleteProductByID,
    SystemData, createSampleData,
)

# Temporary: simulate a 'logged in' customer using the first customer in the system
def get_demo_customer():
    if system.customers:
        return system.customers[0] # e.g. Sarah from createSampleData
    demoCustomer = Customer(system.generateCustomerID(), "Demo Customer")
    system.customers.append(demoCustomer)
    return demoCustomer

def product_list_view(request):

    'Show all products from the system'
    customer = get_demo_customer()
    products = getAllProducts(system)
    context = {"products": products, "customer": customer}
    return render(request, "booth/product_list.html", context)

def add_to_cart_view(request, product_id):

    '''Add 1 unit of a product to the demo customer's "
    cart and redirect to the cart page'''
    customer = get_demo_customer()
    addProductToCustomerCart(system, customer, product_id, quantity = 1)
    return redirect("booth:cart")

def cart_view(request):
    
    'Show the cart contents and total for demo customer'
    customer = get_demo_customer()
    items, total = getCartDetails(system, customer)
    context = {"customer": customer, "items": items, "total": total}
    return render(request, "booth/cart.html", context)

def checkout_view(request):

    '''Create one or more orders from the cart and clear it
    Uses createOrdersFromCartByBooth so each booth gets its own order
    If cart is empty redirects back to the cart page'''
    customer = get_demo_customer()

    #this may create multiple orders (one per booth)
    orders = createOrdersFromCartByBooth(system, customer.customerID)
    noOrdersCreated = (len(orders) == 0)
    if noOrdersCreated: return redirect("booth:cart") #cart empty or nothin valid

    #store all created order IDs in session for confirmaton page
    last_order_ids = [order.orderID for order in orders]
    request.session['last_order_ids'] = last_order_ids

    #keep single ID for backward compatibility
    request.session['last_order_id'] = last_order_ids[0]
    return redirect("booth:order_confirmation") 

def order_confirmation_view(request):
    customer = get_demo_customer()

    #try new multi-order session key 
    order_ids = request.session.get('last_order_ids', None)
    if isinstance(order_ids, int): order_ids = [order_ids]
    if isinstance(order_ids, list) and len(order_ids) > 0:
        orders_details = []
        for oid in order_ids:
            items, total = getOrderDetails(system, oid)
            
            order_obj = None
            for o in system.orders:
                if o.orderID == oid: 
                    order_obj = o
                    break
            booth = getOrderBoothName(system, order_obj) if order_obj else "Unknown Booth"
            status = order_obj.status if order_obj else ""
            orders_details.append({"order_id": oid, "booth": booth, "status": status, "items": items, "total": total})
           
        context = {"customer": customer, "orders_details": orders_details, "multiple_orders": True}
        return render(request, "booth/order_confirmation.html", context)
    
    #fallback: old single order behavier
    orderID = request.session.get('last_order_id')
    if not orderID: return redirect("booth:product_list")
    items, total = getOrderDetails(system, orderID)
    context = {"customer": customer, "items": items, "total": total, "order_id": orderID, "multiple_orders": False}
    return render(request, "booth/order_confirmation.html", context)

def order_history_view(request):
    'Show all past orders for the current (demo) customer'
    customer = get_demo_customer()
    orders = getCustomerOrders(system, customer.customerID)
    context = {"customer": customer, "orders": orders}
    return render(request, "booth/order_history.html", context)

def owner_list_view(request):
    'List all owners so we can pick which dashboard to open'
    owners = getAllBoothOwners(system)
    return render(request, "booth/owner_list.html", 
                  {"owners": owners})

def owner_dashboard_view(request, owner_id):
    'Dashboard for one owner: products + orders + sales total'
    owner = getOwnerByID(system, owner_id)
    if owner is None:
        return redirect("booth:owner_list")
    
    products = getOwnerProducts(system, owner)
    orders = getOwnerOrders(system, owner)
    total_sales = calculateOwnerTotalSales(system, owner)
    owner_booth = getOwnerBoothName(system, owner)
    pending_queue = getBoothQueue(system, owner_booth)

    context = {"owner": owner, "products": products, "orders": orders, "total_sales": total_sales,
               "owner_booth": owner_booth, "pending_queue": pending_queue}
    return render(request, "booth/owner_dashboard.html", context)

def  reset_system_view(request):
    "Development only:"
    "reset in-memory data (products, customer, orders) back to sample data"
    global system
    system = SystemData()
    createSampleData(system)
    return redirect("booth:product_list")

from django.views.decorators.http import require_POST

@require_POST
def owner_update_product_view(request, owner_id, product_id):
    owner = getOwnerByID(system, owner_id)
    if owner is None:
        return redirect("booth:owner_list")
    
    # ensure product belongs to owner
    if product_id not in owner.productIDs:
        return redirect("booth:owner_dashboard", owner_id = owner_id)
    
    new_stock = request.POST.get("stock")
    new_price = request.POST.get("price")

    if new_stock is not None and new_stock != "":
        updateProductStock(system, product_id, new_stock)
    if new_price is not None and new_price != "":
        updateProductPrice(system, product_id, new_price)
    return redirect("booth:owner_dashboard", owner_id = owner_id)

@require_POST
def owner_add_product_view(request, owner_id):
    owner = getOwnerByID(system, owner_id)
    if owner is None: return redirect("booth:owner_list")
    
    name = request.POST.get("name", "").strip()
    boothName = request.POST.get("boothName", "").strip()
    price = request.POST.get("price", "").strip()
    stock = request.POST.get("stock", "").strip()

    missing = (name == "" or boothName == "" or price == "" or stock == "")
    if missing: return redirect("booth:owner_dashboard", owner_id = owner_id)

    addNewProductForOwner(system, owner, name = name, boothName = boothName, price = float(price), stock = int(stock))
    return redirect("booth:owner_dashboard", owner_id = owner_id)

@require_POST
def owner_mark_order_processed_view(request, owner_id, order_id):
    owner = getOwnerByID(system, owner_id)
    if owner is None: return redirect("booth:owner_list")

    # we keep it simple: allow marking processed if the order contains owner products
    setOrderStatus(system, order_id, "Processed")

    # remove from that booth queue
    # find the order obj
    target_order = None
    for o in system.orders:
        if o.orderID == order_id:
            target_order = o
            break
    if target_order is not None:
        boothName = getOrderBoothName(system, target_order)
        removeOrderFromQueue(system, boothName, order_id)

    return redirect("booth:owner_dashboard", owner_id = owner_id)

@require_POST
def owner_delete_product_view(request, owner_id, product_id):
    owner = getOwnerByID(system, owner_id)
    if owner is None:
        return redirect("booth:owner_list")
    
    # remove product from system + from owner's product list
    deleted = deleteProductByID(system, owner, product_id)
    return redirect ("booth:owner_dashboard", owner_id = owner_id)