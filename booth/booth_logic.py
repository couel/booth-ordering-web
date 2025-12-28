'''
Booth Ordering System - Core Logic (No UI)

All the logic for:
- Products
- Customers(cart, revently viewed, order history)
- Booth owners(product managment, sales)
- Orders and order items
- System data (lists + queue)

Sections are labeled with "Team Part..."
so team can see which part you are responsible for

No menus, no input(), ni prints -> logic only '''
...
'''
Team Part A - Core Classes / Models
- Product
- Customer
- BoothOwner
- OrderItem
- Order 
'''
...
#Define the Product Class
class Product:

    'Represent a single product sold at a booth'
    def __init__(self, productID, name, price, boothName, stock = 0):
        
        ''' Create a new product
        productID : unique identifier for the product
        name      : product name (e.g. "Iced Tea")
        price     : price in SAR
        boothName : name of the booth selling this product
        stock     : how many units are available '''
        self.productID = productID
        self.name = name
        self.price = price
        self.boothName = boothName
        self.stock = stock

    def updatePrice(self, newPrice):

        ''' Update the product's price
        Raises ValueError if price is -tive '''
        priceNegative = newPrice < 0
        if priceNegative: raise ValueError("Price cannot be negative.")
        self.price = newPrice

    def decreaseStock(self, quantity):

        ''' Decrease the stock by a certain quantity
        - if quantity is -tive -> error
        - if quantity >= current stock -> stock becomes 0
        - otherwise -> subtract quantitiy from stock '''
        quantityNegative = quantity < 0
        quantityEatsAllStock = quantity >= self.stock 
        if quantityNegative: raise ValueError("Quantity cannot be negative.")
        if quantityEatsAllStock: self.stock = 0
        else: self.stock -= quantity
    
    def __str__(self):

        'Return a formatted string with basic product info'
        return f"Product: {self.productID} {self.name}, Booth: {self.boothName} - {self.price:.2f} SAR, Stock: {self.stock}"
    
#Define the Customer Class
class Customer:

    ''' Represent a customer using the system. Has:
    - a cart (dictionary)
    - order history (list of order IDs)
    - a stack of recently viewed products '''
    def __init__(self, customerID, name):

        ''' Create a new customer
        customerID : unique identifier for the customer
        name       : customer name '''
        self.customerID = customerID
        self.name = name
        self.cart = {} #{productID: quantity}
        self.orderIDs = [] #list of order IDs
        self.recentlyViewed = [] #acts as a stack of product IDs (last viewed at the end)

    def addToCart(self, productID, quantity = 1):
        
        ''' Add quantity of a product to the cart
        - quantity must be +tive
        - if already in cart -> increase quantity '''
        quantityInvalid = quantity <= 0
        if quantityInvalid: raise ValueError("Quantity must be positive.")
        currentQuantity = self.cart.get(productID, 0)
        self.cart[productID] = currentQuantity + quantity

    def removeFromCart(self, productID, quantity = 1):

        ''' Reduce quantity of a product in the cart
        - quantity must be +tive
        - if quantity becomes 0 or less -> remove the product from the cart
        - if profuct not in cart -> nothing happens '''
        quantityInvalid = quantity <= 0
        if quantityInvalid: raise ValueError("Quantity must be positive.")
        productInCart = productID in self.cart
        if productInCart:
            self.cart[productID] -= quantity
            productEmpty = self.cart[productID] <= 0
            if productEmpty:
                del self.cart[productID]
    
    def clearCart(self): self.cart.clear() 
    'Remove all products from the cart'

    def pushRecentlyViewed(self, productID): self.recentlyViewed.append(productID)
    ''' Push a product ID onto the recentlyViewed stack
    The last viewed product is at the end of the list '''

    def getRecentlyViewed(self, limit):

        ''' Return the last 'limit' product IDs from the recentlyViewed stack
        Does not modify the stack '''
        limitInvalid = limit <= 0
        if limitInvalid: return []
        return self.recentlyViewed[-limit:]

#Define the BoothOwner Class    
class BoothOwner:

    ''' Represents a booth owner (seller)
    keeps track of product IDs and order IDs related to this owner '''
    def __init__(self, ownerID, name):

        '''
        ownerID : unique identifier for the owner
        name    : name of the booth owner '''
        self.ownerID = ownerID
        self.name = name
        self.productIDs = [] #product IDs this owner owns
        self.orderIDs = [] #order IDs that include this owner's products
    
    def addProductID(self, productID):

        'Link a product ID to this owner'
        productNotLinkedYet = productID not in self.productIDs
        if productNotLinkedYet: self.productIDs.append(productID)
    
    def removeProductID(self, productID):

        'Unlink a product ID fromt his owner'
        productLinked = productID in self.productIDs
        if productLinked: self.productIDs.remove(productID)  

    def addOrderID(self, orderID):

        'Record an order ID that includes this owners products'
        orderNotRecorded = orderID not in self.orderIDs
        if orderNotRecorded: self.orderIDs.append(orderID)

    def calculateTotalSales(self, orders, products):

        ''' Calculate the total sales for this owner over all orders
        Only counts order itemes whose productID belongs to this owner '''
        totalSales = 0.0
        productOwnerMap = { ownerProduct.productID: ownerProduct
                           for ownerProduct in products
                           if ownerProduct.productID in self.productIDs}
        for order in orders:
            for item in order.items:
                itemIsOwnerProduct = item.productID in productOwnerMap
                if itemIsOwnerProduct: totalSales += item.getLineTotal()
        return totalSales

#Define the OrderItem Class  
class OrderItem:

    'Represents one product line inside an order'
    def __init__(self, productID, quantity, unitPrice): 

        '''
        productID : ID of the product
        quantity  : how many units
        unitPrice : price of one unit at order time '''
        self.productID = productID
        self.quantity = quantity
        self.unitPrice = unitPrice

    def getLineTotal(self):

        ''' Returns quantitiy x unitPrice
        Basic validation on quantity and price '''
        quantityNegative = self.quantity < 0
        unitPriceNegative = self.unitPrice < 0
        if quantityNegative: raise ValueError("Quantity cannot be negative.")
        if unitPriceNegative: raise ValueError("Unit price cannot be negative.")
        return self.quantity * self.unitPrice

 #Define the Order class    
class Order:

    'Represents a complete order'
    def __init__(self, orderID, CustomerID, boothName, items, status = 'Pending'):

        '''
        orderID    : unique identifier
        customerID : which customer placed this order
        boothname  : booth that will fulfill the order
        items      : list of OrderItem
        status     : for example 'Pending', 'Processing', 'Completed' '''
        self.orderID = orderID
        self.customerID = CustomerID
        self.boothName = boothName
        self.items = items #list of OrderItem
        self.status = status
    
    def getTotal(self): return sum(item.getLineTotal() for item in self.items)
    'Return the total cost of the order'

    def setStatus(self, newStatus): self.status = newStatus
    'Change the status of the order'

    def __str__(self):
        'Return a formaatted summary of the order'
        return f"Order: {self.orderID} for Customer {self.customerID}, Booth: {self.boothName}, Status: {self.status}, Total: {self.getTotal():.2f} SAR"

...
'Team Part B - SystemData (central storage + ID helpers)'
...
from collections import deque
#Define the SystemData class
class SystemData:
    
    ''' Central storage for all products, customers, owners, 
    orders, and the queue of pending orders '''
    def __init__(self):
        self.products = [] #list of Product
        self.customers = [] #list of Customer
        self.boothOwners = [] #list of BoothOwner
        self.orders = [] #list of Order

        #Queue per booth: { boothName: [orderID, ...]}
        self.pendingOrdersByBooth = {} 

        #Queue of pending orders (stores order IDs)
        self.pendingOrders = deque()

        #Internal counters for auto-generated IDs
        self._next_productID = 1
        self._next_customerID = 1
        self._next_ownerID = 1
        self._next_orderID = 1
    
    #-------- ID generaters --------

    def generateProductID(self):

        'Generate a new product ID'
        newID = self._next_productID
        self._next_productID += 1
        return newID
    
    def generateCustomerID(self):

        'Generate a new customer ID'
        newID = self._next_customerID
        self._next_customerID += 1
        return newID
    
    def generateOwnerID(self):

        'Generate a new booth owner ID'
        newID = self._next_ownerID
        self._next_ownerID += 1
        return newID
    
    def generateOrderID(self):

        'Generate a new order ID'
        newID = self._next_orderID
        self._next_orderID += 1
        return newID
    
    #-------- Lookup helpers --------

    def findProductByID(self, productID):

        'Find and return a Product by its ID, or None if not found'
        for product in self.products:
            isTarget = product.productID == productID
            if isTarget: return product
        return None
    
    def findCustomerByID(self, customerID):

        'Find and return a Customer by its ID, or None if not found'
        for customer in self.customers:
            isTarget = customer.customerID == customerID
            if isTarget: return customer
        return None
    
    def findOwnerByID(self, ownerID):

        'Find and return a BoothOwner by its ID, or None if not found'
        for owner in self.boothOwners:
            isTarget = owner.ownerID == ownerID
            if isTarget: return owner
        return None
    
    def findOrderByID(self, orderID):

        'Find and return an Order by its ID, or None if not found'
        for order in self.orders:
            isTarget = order.orderID == orderID
            if isTarget: return order
        return None
    
    #-------- "get all" helpers (used by front-end) --------
    
    'Return a shallow copy of all products'
    def getAllProducts(self): return list(self.products)

    'Return a shallow copy of all customers'
    def getAllCustomers(self): return list(self.customers)

    'Return a shallow copy of all booth owners'
    def getAllOwners(self): return list(self.boothOwners)

    'Return a shallow copy of all orders'
    def getAllOrders(self): return list(self.orders)
...
'''
Team Part C - Customer Logic
- browsing products
- recently viewed stack
- cart logic
- creating orders from cart
'''
...
''' Return a copy of all products 
(used by the front-end to show the list)'''
def getAllProducts(system): return system.getAllProducts()

def viewProductDetails(system, customer, productID):
    
    ''' Return the product and record it as recently viewed by the customer
    If product is not found returns None and does not modify the stack '''
    product = system.findProductByID(productID)
    productFound = product is not None
    if productFound: customer.pushRecentlyViewed(productID)
    return product
    
def addProductToCustomerCart(system, customer, productID, quantity):
        
    ''' Add a product to the customer's cart
    Returns True if successful, False if product is missing '''
    product = system.findProductByID(productID)
    productMissing = product is None
    if productMissing: return False
    customer.addToCart(productID, quantity)
    return True
    
def removeProductFromCustomerCart(customer, productID, quantity):
    
    ''' Wrapper function to remove or reduce a product in the customer's cart
    Calls Customer.removeFromCart internally '''
    customer.removeFromCart(productID, quantity)

def getCartDetails(system, customer):

    ''' Convert the customer's cart dictionary into:
    - a list of OrderItem objects (not saved as an order yet)
    - the total price of the cart
    Returns: (itemsList, totalAmount) '''
    items, total = [], 0.0
    for productID, quantity in customer.cart.items():
        product = system.findProductByID(productID)
        productMissing = product is None
        if productMissing: continue
        lineItem = OrderItem(productID = productID, quantity = quantity, unitPrice = product.price)
        items.append(lineItem)
        total += lineItem.getLineTotal()
    return items, total
    
def createOrderFromCart(system, customerID, boothName):

    ''' Turn the cart of a given customer into a new Order
    Steps:
    1 Find the customer
    2 If cart is empty -> return None
    3 For each product in the cart:
      - find the product
      - decrease stock
      - create an OrderItem
    4 Create a new Order with status 'Pending' 
    5 Append to system.orders
    6 Add orderID to customer's orderIDs
    7 Enqueue order per booth (pendingOrdersByBooth)
    8 Clear the customer's cart '''
    customer = system.findCustomerByID(customerID)
    customerMissing = customer is None
    if customerMissing: return None
    cartEmpty = not customer.cart
    if cartEmpty: return None
    items = []
    
    for productID, quantity in customer.cart.items():
        product = system.findProductByID(productID)
        productMissing = product is None
        if productMissing: continue
        
        #decrease product stock (simple rule)
        product.decreaseStock(quantity)
        item = OrderItem(productID = productID, quantity = quantity, unitPrice = product.price)
        items.append(item)
        
    itemsEmpty = len(items) == 0
    if itemsEmpty: return None       
    newOrderID = system.generateOrderID()
    order = Order(orderID = newOrderID,
                  CustomerID = customer.customerID,
                  boothName = boothName,
                  items = items,
                  status = 'Pending')
        
    system.orders.append(order)
    customer.orderIDs.append(order.orderID)

    #enqueue in global queue (old) and per-booth queueu (new)
    system.pendingOrders.append(order.orderID)
    enqueueOrder(system, boothName, order.orderID)

    customer.clearCart()
    return order

def createOrdersFromCartByBooth(system, customerID):
    ''' Turn the cart of a given customer into 
    multiple orders one order per booth
    Steps:
    1 Find the customer
    2 If cart is empty -> return []
    3 For each product in the cart:
      - find the product
      - decrease stock
      - create an OrderItem
      - group items by boothName
    4 For each booth create a separate Order with status 'Pending'
    5 Append each order to system.orders
    6 Add each orderID to customer's orderIDs
    7 Enqueue each order into:
      - system.pendingOrders (global queue)
      - pendingOrdersByBooth[boothName] (per-booth queue)
    8 Clear the customer's cart
    Returns: list of created Order objects (could be empty) '''
    customer = system.findCustomerByID(customerID)
    customerMissing = customer is None
    if customerMissing: return []
    cartEmpty = not customer.cart
    if cartEmpty: return []
    
    #boothName -> list[OrderItem]
    itemsByBooth = {}

    #-------- build items per booth --------
    for productID, quantity in customer.cart.items():
        product = system.findProductByID(productID)
        productMissing = product is None
        if productMissing: continue
        
        #decrease stock is system (simple rule)
        product.decreaseStock(quantity)
        lineItem = OrderItem(productID = productID, quantity = quantity, unitPrice = product.price)
        
        boothName = product.boothName
        boothList = boothName not in itemsByBooth
        if boothList: itemsByBooth[boothName] = []
        itemsByBooth[boothName].append(lineItem)

    #if somehow nothin valid was created
    anyItems = any(len(itemList) > 0 for itemList in itemsByBooth.values())
    if not anyItems: return []
    createdOrders = []

    #-------- create one order per booth --------
    for boothName, items in itemsByBooth.items():
        itemsEmpty = len(items) == 0
        if itemsEmpty: continue

        newOrderID = system.generateOrderID()
        order = Order(orderID = newOrderID,
                  CustomerID = customer.customerID,
                  boothName = boothName,
                  items = items,
                  status = 'Pending')
        
        system.orders.append(order)
        customer.orderIDs.append(order.orderID)

        #enqueue in both global and per-booth queueus
        system.pendingOrders.append(order.orderID)
        enqueueOrder(system, boothName, order.orderID)
        
        createdOrders.append(order)
    customer.clearCart()
    return createdOrders
    
def getCustomerOrders(system, customerID):

    'Return a list of orders that belong to a speceific customer'
    result = []
    for order in system.orders:
        belongsToCustomer = order.customerID == customerID
        if belongsToCustomer: result.append(order)
    return result
    
def getCustomerRecentlyViewedProducts(system, customer, limit):

    ''' Return Product objects for the last 'limit' products viewed by this customer
    Uses the customer's recentlyViewed stack internally '''
    productIDs = customer.getRecentlyViewed(limit)
    #Reverse -> most recent first
    productIDs = list(reversed(productIDs))
    products = []
    for productID in productIDs:
        product = system.findProductByID(productID)
        productFound = product is not None
        if productFound: products.append(product)
    return products
...
'''
Team Part D - Booth Owner Logic
- product management
- reading and updating
- using the pendingOrders queue
'''
...
def addNewProduct(system, owner, name, price, boothName, stock):

    ''' Create and register a new product owned by 'owner'
    Raises errors if price or stock are -tive '''
    priceNegative, stockNegative = price < 0, stock < 0
    if priceNegative: raise ValueError("Price cannot be negative.")
    if stockNegative: raise ValueError("Stock cannot be negative.")
    
    newProductID = system.generateProductID()
    product = Product(productID = newProductID,
                      name = name,
                      price = price,
                      boothName = boothName,
                      stock = stock)
        
    system.products.append(product)
    owner.addProductID(product.productID)
    return product
    
def updateProductInfo(system, owner, productID, newName = None, newPrice = None, newStock = None):

    ''' Update product info (name, price, stock) if the product belongs to this owner
    Returns:
    True -> updated successfully
    False -> product not found or not owned by this owner '''
    product = system.findProductByID(productID)
    productMissing = product is None
    if productMissing: return False
    
    productNotOwnedByOwner = product.productID not in owner.productIDs
    if productNotOwnedByOwner: return False
    hasNewName = newName is not None
    if hasNewName: product.name = newName
    hasNewPrice = newPrice is not None
    if hasNewPrice: product.updatePrice(newPrice)
    hasNewStock = newStock is not None
    if hasNewStock:
        stockNegative = newStock < 0
        if stockNegative:
            raise ValueError("Stock cannot be negative.")
        product.stock = newStock
    return True
    
def removeProduct(system, owner, productID):

    ''' (Older version) Remove a product from the system if it belongs to the owner
    Returns:
    True -> product removed
    False -> product not found or not owned by this owner 
    #(update) kept for compatibility but deleteProductByID is the clearer one '''
    product = system.findProductByID(productID)
    productMissing = product is None
    if productMissing: return False
    productNotOwnedByOwner = product.productID not in owner.productIDs
    if productNotOwnedByOwner: return False
    
    newProducts = []
    for existingProduct in system.products:
        isTarget = existingProduct.productID == productID
        if not isTarget: newProducts.append(existingProduct)
    system.products = newProducts

    owner.removeProductID(productID)
    return True
     
def setOrderStatus(system, orderID, newStatus):

    ''' Update the status of an order and return True on success, False if not found
    (Used by owner dashboard to mark orders as processed) '''
    order = system.findOrderByID(orderID)
    orderMissing = order is None
    if orderMissing: return False
    order.setStatus(newStatus)
    return True
    
def processNextPendingOrder(system):

    ''' Take the next pending order ID from the (old) global queue and return the Order
    - Uses FIFO order (queue)
    - Skips any IDs that no longer match actual orders
    - Returns None if no pending orders exist '''
    while system.pendingOrders:
        orderID = system.pendingOrders.popleft()
        order = system.findOrderByID(orderID)
        orderFound = order is not None
        if orderFound: return order
    return None
    
def getOwnerSalesTotal(system,owner):
    'Helper wrapper that uses BoothOwner.calculateTotalSales()'
    return owner.calculateTotalSales(system.orders, system.products)
...
'''
Team Part E - Admin / System Helpers
- simple getters
- sample data to test logic
'''
...
def getAllBoothOwners(system):
    'Return a copr of all booth owners'
    return system.getAllOwners()
    
def getAllOrders(system):
    'Return a copy of all orders'
    return system.getAllOrders()

...
def getOwnerByID(system, ownerID):
    'Find owner by ID (wrapper around SystemData.findOwnerByID)'
    return system.findOwnerByID(ownerID)

def getOwnerProducts(system, owner):
    'Return all Product objects owned by this owner'
    ownerProductIDs = set(owner.productIDs)
    result = []
    for product in system.products:
        isOwnerProduct = product.productID in ownerProductIDs
        if isOwnerProduct: result.append(product)
    return result

def getOwnerOrders(system, owner):
    'Returns all orders that contain at least one product from this owner'
    ownerProductID = set(owner.productIDs)
    ownerOrders = []
    for order in system.orders:
        for item in order.items:
            if item.productID in ownerProductID:
                ownerOrders.append(order)
                break
    return ownerOrders

def calculateOwnerTotalSales(system, owner):
    'Calculate total sales for this owner across all orders'
    ownerProductIDs = set(owner.productIDs)
    total = 0.0
    for order in system.orders:
        for item in order.items:
            if item.productID in ownerProductIDs:
                total += item.getLineTotal()
    return total

def createSampleData(system):

    ''' Create sample owners, products, and customers for testing
    This is optional but helpfulmto quickly check tht logic is working '''
        
    #-------- Owners --------
    ownerCoffee = BoothOwner(ownerID = system.generateOwnerID(), name = "Coffee Booth")
    ownerSnack = BoothOwner(ownerID = system.generateOwnerID(), name = "Snack Booth")
    system.boothOwners.append(ownerCoffee)
    system.boothOwners.append(ownerSnack)

    #-------- Products --------
    product1 = Product(productID = system.generateProductID(),
                       name = "Iced Tea",
                       price = 12.50,
                       boothName = "Coffee Booth",
                       stock = 20)
        
    product2 = Product(productID = system.generateProductID(),
                       name = "Chocolate Cookies",
                       price = 5.00,
                       boothName = "Snack Booth",
                       stock = 15)
        
    product3 = Product(productID = system.generateProductID(),
                      name = "Tomato Chips",
                      price = 14.00,
                      boothName = "Snack Booth",
                      stock = 11)
        
    product4 = Product(productID = system.generateProductID(),
                       name = "Mango Ice Cream",
                       price = 10.00,
                       boothName = "Snack Booth",
                       stock = 3)
        
    system.products.append(product1)
    system.products.append(product2)
    system.products.append(product3)
    system.products.append(product4)

    ownerCoffee.addProductID(product1.productID)
    ownerSnack.addProductID(product2.productID)
    ownerSnack.addProductID(product3.productID)
    ownerSnack.addProductID(product4.productID)

    #-------- Customers --------
    customer1 = Customer(customerID = system.generateCustomerID(),name = 'Sarah')
        
    customer2 = Customer(customerID = system.generateCustomerID(), name = 'Falwa')
        
    customer3 = Customer(customerID = system.generateCustomerID(), name = 'Maryah')
        
    system.customers.append(customer1)
    system.customers.append(customer2)
    system.customers.append(customer3)

def getOrderDetails(system, orderID):
    ''' Convenience helper: return (items, total) for a given order ID
    If not found -> ([], 0) '''
    for order in system.orders:
        if order.orderID == orderID:
            return order.items, order.getTotal()
    return [], 0.0

def getProductByID(system, productID):
    'Simple wrapper using system.products (used by queue helpers)'
    for p in system.products:
        if p.productID == productID: return p
    return None

def updateProductStock(system, productID, newStock):
    'Update stock for a product, returning Ture/False'
    p = getProductByID(system, productID)
    if p is None: return False
    p.stock = int(newStock)
    return True

def updateProductPrice(system, productID, newPrice):
    'Update price for a product, returning True/False'
    p = getProductByID(system, productID)
    if p is None: return False
    p.price = float(newPrice)
    return True

def addNewProductForOwner(system, owner, name, boothName, price, stock):
    'Simple helperused by the django owner dashboard to add a product'
    new_id = system.generateProductID()
    p = Product(productID = new_id, name = name, price = float(price), boothName = boothName, stock = int(stock))
    #add to system + owner
    system.products.append(p)
    owner.productIDs.append(new_id)
    return p

#-------- Per-booth queue helpers (for data structure requirement) --------

def enqueueOrder(system, boothName, orderID):
    'Enqueue an order ID for a specific booth'
    if boothName not in system.pendingOrdersByBooth:
        system.pendingOrdersByBooth[boothName] = []
    system.pendingOrdersByBooth[boothName].append(orderID) # enqueue (FIFO)

def dequeueOrder(system, boothName):
    'Dequeue the next pending order ID for a booth (or None)'
    if boothName not in system.pendingOrdersByBooth: return None
    if len(system.pendingOrdersByBooth[boothName]) == 0: return None
    return system.pendingOrdersByBooth[boothName].pop(0) # dequeue (FIFO)

def removeOrderFromQueue(system, boothName, orderID):
    'Remove a specific order ID from a booth,s queue'
    if boothName not in system.pendingOrdersByBooth: return False
    q = system.pendingOrdersByBooth[boothName]
    if orderID in q: 
        q.remove(orderID)
        return True
    return False

def getBoothQueue(system, boothName):
    'Return the list of pending order IDs for a booth'
    return system.pendingOrdersByBooth.get(boothName, [])

def getOrderBoothName(system, order):
    ''' Best effort:
    if order has boothName attribute, use it
    else iinfer from first item product's boothName '''
    if hasattr(order, 'boothName') and order.boothName: return order.boothName
    if hasattr(order, 'items') and len(order.items) > 0:
        first_item = order.items[0]
        p = getProductByID(system, first_item.productID) 
        if p is not None: return p.boothName
    return "Unknown Booth"

def getOwnerBoothName(system, owner):
    'Infer booth name from owners first product'
    if hasattr(owner, 'productIDs') and len(owner.productIDs) > 0:
        pid = owner.productIDs[0]
        p = getProductByID(system, pid)
        if p is not None: return p.boothName
    return "Unknown Booth"

def deleteProductByID(system, owner, productID):
    ''' Completely remove a product from the system if it belongs to this owner
    Steps:
    Make sure the product exists
    Make sure it is owned by this owner
    Remove if from system.products
    Remove its ID from owner.productIDs
    Remove it from everu customer's cart
    Returns True if removed, False otherwise '''
    #Check that the product exists
    product = system.findProductByID(productID)
    productMissing = product is None
    if productMissing: return False

    #Check that this owner actually owns the product
    productNotOwnedByOwner = productID not in owner.productIDs
    if productNotOwnedByOwner: return False

    #Remove from system.products
    newProducts = []
    for existingProduct in system.products:
        isTarget = existingProduct.productID == productID
        if not isTarget: newProducts.append(existingProduct)
    system.products = newProducts

    #Remove from owner.productIDs
    owner.removeProductID(productID)

    #Remove from every customer's cart (if present)
    for customer in system.customers:
        hasCartDict = hasattr(customer, 'cart') and isinstance(customer.cart, dict)
        if hasCartDict and productID in customer.cart:
            del customer.cart[productID]
    return True

#-------- Global system instance (used by django views) --------
system = SystemData()
createSampleData(system)