from django.shortcuts import get_object_or_404, redirect, render
from django.http.response import HttpResponse, JsonResponse
from django.views.generic import DetailView
from .models import Banner,Category,Brand,Product,ProductAttribute,CartOrder,CartOrderItems,ProductReview,Wishlist,UserAddressBook,Profile
from django.db.models import Max, Min, Count,Avg
from django.db.models.functions import ExtractMonth
from django.template.loader import render_to_string
from .forms import SignupForm, ReviewAdd, AddressBookForm,ProfileForm, CustomerForm
from django.core.mail import message, send_mail
from django.contrib import messages
from django.contrib.auth import login,authenticate
from django.contrib.auth.decorators import login_required
#paypal
from django.urls import reverse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from paypal.standard.forms import PayPalPaymentsForm
import stripe
import json
stripe.api_key = settings.STRIPE_SECRET_KEY 

# Home Page
def home (request):
    banners = Banner.objects.all().order_by('-id')
    data = Product.objects.filter(is_featured = True).order_by('-id')
    return render (request, 'home.html', {'data': data, 'banners': banners})

#Category
def category_list(request):
    data = Category.objects.all().order_by('-id')
    return render(request, 'category_list.html',{'data':data})

#Brand
def brand_list(request):
    data = Brand.objects.all().order_by('-id')
    return render(request, 'brand_list.html',{'data':data})

# Product List
def product_list(request):
    total_data = Product.objects.count()
    data = Product.objects.all().order_by('-id')[:9] # Change amout if wan display more products first
    min_price = ProductAttribute.objects.aggregate(Min('price'))
    max_price = ProductAttribute.objects.aggregate(Max('price'))
    return render(request, 'product_list.html',
        {
            'data':data,
            'total_data' : total_data,
            'min_price':min_price,
            'max_price':max_price,
        }
        )

#Product List According to Category
def categorty_product_list(request, cat_id):
    category = Category.objects.get(id= cat_id)
    data = Product.objects.filter(category = category).order_by('-id') 
    return render(request, 'category_product_list.html',{
            'data':data,
            })

#Product List According to Brand
def brand_product_list(request, brand_id):
    category = Brand.objects.get(id= brand_id)
    data = Product.objects.filter(brand = category).order_by('-id')
    return render(request, 'category_product_list.html',{
            'data':data, 
            })

# Product Detail
def product_detail(request, slug, id):
    product=Product.objects.get(id=id)
    related_products=Product.objects.filter(category=product.category).exclude(id=id)[:4]
    flavours=ProductAttribute.objects.filter(product=product).values('flavour__id','flavour__title').distinct()
    sizes=ProductAttribute.objects.filter(product = product).values('size__id', 'size__title','price','flavour__id').distinct()
    reviewForm=ReviewAdd()

    # Check
    canAdd=True
    # End

    # Fetch Reviews
    reviews=ProductReview.objects.filter(product=product)
    # End

    # Fetch avg rating for reviews
    avg_reviews=ProductReview.objects.filter(product=product).aggregate(avg_rating=Avg('review_rating'))
    # End

    return render(request, 'product_detail.html',{'data': product,'related':related_products,'flavours':flavours,'sizes':sizes,'form':reviewForm,'canAdd':canAdd,'reviews':reviews,'avg_reviews':avg_reviews})

# Search
def search (request):
    q = request.GET['q']
    data = Product.objects.filter(title__icontains = q).order_by('-id')
    return render (request, 'search.html', {'data': data})

# Filter Data 
def filter_data(request):
    flavours = request.GET.getlist('flavour[]')
    categories = request.GET.getlist('category[]')
    brands = request.GET.getlist('brand[]')
    sizes = request.GET.getlist('size[]')
    minPrice = request.GET['minPrice']
    maxPrice = request.GET['maxPrice']
    allproducts = Product.objects.all().order_by('-id').distinct()
    allproducts= allproducts.filter(productattribute__price__gte = minPrice)
    allproducts= allproducts.filter(productattribute__price__lte = maxPrice)
    if len(flavours)>0:
        allproducts= allproducts.filter(productattribute__flavour__id__in = flavours).distinct()
    if len(categories)>0:
        allproducts= allproducts.filter(category__id__in = categories).distinct()
    if len(brands)>0:
        allproducts= allproducts.filter(brand__id__in = brands).distinct()
    if len(sizes)>0:
        allproducts= allproducts.filter(productattribute__size__id__in = sizes).distinct()
    t = render_to_string('ajax/product-list.html', {'data': allproducts})
    return JsonResponse ({'data': t})

# Load More Data
def load_more_data(request):
	offset=int(request.GET['offset'])
	limit=int(request.GET['limit'])
	data=Product.objects.all().order_by('-id')[offset:offset+limit]
	t=render_to_string('ajax/product-list.html',{'data':data})
	return JsonResponse({'data':t}
)

# Add to cart
def add_to_cart(request):
	#del request.session['cartdata']
	cart_p={}
	cart_p[str(request.GET['id'])]={
		'image':request.GET['image'],
		'title':request.GET['title'],
		'qty':request.GET['qty'],
		'price':request.GET['price'],
	}
	if 'cartdata' in request.session:
		if str(request.GET['id']) in request.session['cartdata']:
			cart_data=request.session['cartdata']
			cart_data[str(request.GET['id'])]['qty']=int(cart_p[str(request.GET['id'])]['qty'])
			cart_data.update(cart_data)
			request.session['cartdata']=cart_data
		else:
			cart_data=request.session['cartdata']
			cart_data.update(cart_p)
			request.session['cartdata']=cart_data
	else:
		request.session['cartdata']=cart_p
	return JsonResponse({'data':request.session['cartdata'],'totalitems':len(request.session['cartdata'])})

# Cart List Page
def cart_list(request):
	total_amt=0
	if 'cartdata' in request.session:
		for p_id,item in request.session['cartdata'].items():
			total_amt+=int(item['qty'])*float(item['price'])
		return render(request, 'cart.html',{'cart_data':request.session['cartdata'],'totalitems':len(request.session['cartdata']),'total_amt':total_amt})
	else:
		return render(request, 'cart.html',{'cart_data':'','totalitems':0,'total_amt':total_amt})

# Delete Cart Item
def delete_cart_item(request):
    p_id=str(request.GET['id'])
    if 'cartdata' in request.session:
        if p_id in request.session['cartdata']:
            cart_data=request.session['cartdata']
            del request.session['cartdata'][p_id]
            request.session['cartdata']=cart_data
    total_amt=0
    for p_id,item in request.session['cartdata'].items():
        total_amt+=int(item['qty'])*float(item['price'])
    t=render_to_string('ajax/cart-list.html',{'cart_data':request.session['cartdata'],'totalitems':len(request.session['cartdata']),'total_amt':total_amt})
    return JsonResponse({'data':t,'totalitems':len(request.session['cartdata'])})

# Update Cart Item
def update_cart_item(request):
    p_id=str(request.GET['id'])
    p_qty=request.GET['qty']
    if 'cartdata' in request.session:
        if p_id in request.session['cartdata']:
            cart_data=request.session['cartdata']
            cart_data[str(request.GET['id'])]['qty']=p_qty
            request.session['cartdata']=cart_data
    total_amt=0
    for p_id,item in request.session['cartdata'].items():
        total_amt+=int(item['qty'])*float(item['price'])
    t=render_to_string('ajax/cart-list.html',{'cart_data':request.session['cartdata'],'totalitems':len(request.session['cartdata']),'total_amt':total_amt})
    return JsonResponse({'data':t,'totalitems':len(request.session['cartdata'])})

# Sign Up
def signup(request):
    if request.method=='POST':
        form=SignupForm(request.POST)
        if form.is_valid():
            form.save()
            username=form.cleaned_data.get('username')
            pwd=form.cleaned_data.get('password1')
            user=authenticate(username=username,password=pwd)
            login(request,user)
            return redirect('home.html')
    form=SignupForm
    return render(request, 'registration/signup.html',{'form':form})

# Checkout
@login_required
def checkout(request):
	total_amt=0
	totalAmt=0
	if 'cartdata' in request.session:
		for p_id,item in request.session['cartdata'].items():
			totalAmt+=int(item['qty'])*float(item['price'])
		# Order
		order=CartOrder.objects.create(
				user=request.user,
				total_amt=totalAmt
			)
		# End
		for p_id,item in request.session['cartdata'].items():
			total_amt+=int(item['qty'])*float(item['price'])
			# OrderItems
			items=CartOrderItems.objects.create(
				order=order,
				invoice_no='INV-'+str(order.id),
				item=item['title'],
				image=item['image'],
				qty=item['qty'],
				price=item['price'],
				total=float(item['qty'])*float(item['price'])
				)
			# End
		# Process Payment
		host = request.get_host()
		paypal_dict = {
		    'business': settings.PAYPAL_RECEIVER_EMAIL,
		    'amount': total_amt,
		    'item_name': 'OrderNo-'+str(order.id),
		    'invoice': 'INV-'+str(order.id),
		    'currency_code': 'MYR',
		    'notify_url': 'http://{}{}'.format(host,reverse('paypal-ipn')),
		    'return_url': 'http://{}{}'.format(host,reverse('payment_done')),
		    'cancel_return': 'http://{}{}'.format(host,reverse('payment_cancelled')),
		}
		form = PayPalPaymentsForm(initial=paypal_dict)
		address=UserAddressBook.objects.filter(user=request.user,status=True).first()
		return render(request, 'checkout.html',{'cart_data':request.session['cartdata'],'totalitems':len(request.session['cartdata']),'total_amt':total_amt,'form':form,'address':address})

@csrf_exempt
def payment_done(request):
	returnData=request.POST
	return render(request, 'payment-success.html',{'data':returnData})


@csrf_exempt
def payment_canceled(request):
	return render(request, 'payment-fail.html')

# Stripe Payment 
def checkout_session(request):
    total_amt=0
    totalAmt=0
    if 'cartdata' in request.session:
	    for p_id,item in request.session['cartdata'].items():
		    totalAmt+=int(item['qty'])*float(item['price'])
		# Order
	    order=CartOrder.objects.create(
				user=request.user,
				total_amt=totalAmt
			)
		# End
	    for p_id,item in request.session['cartdata'].items():
		    total_amt+=int(item['qty'])*float(item['price'])
			# OrderItems
		    items=CartOrderItems.objects.create(
				order=order,
				invoice_no='INV-'+str(order.id),
				item=item['title'],
				image=item['image'],
				qty=item['qty'],
				price=item['price'],
				total=float(item['price'])
				)
			# End
    session = stripe.checkout.Session.create(
    payment_method_types=['card'],
    line_items=[{
      'price_data': {
        'currency': 'myr',
        'product_data': {
          'name': 'Payment for WowHealth Store',
        },
        'unit_amount':int(items.total*100),
      },
      'quantity': items.qty,
    }],
    mode='payment',
    success_url='http://127.0.0.1:8000/payment-done/',
    cancel_url='http://127.0.0.1:8000/payment-cancelled/',
  )

    return redirect(session.url, code=303)




# Save Review
def save_review(request,pid):
    product=Product.objects.get(pk=pid)
    user=request.user
    review=ProductReview.objects.create(
        user=user,
        product=product,
        review_text=request.POST['review_text'],
        review_rating=request.POST['review_rating'],
    )
    data={
        'user':user.username,
        'review_text':request.POST['review_text'],
        'review_rating':request.POST['review_rating'],
    }

    # Fetch avg rating for reviews
    avg_reviews=ProductReview.objects.filter(product=product).aggregate(avg_rating=Avg('review_rating'))
    # End

    return JsonResponse({'bool':True,'data':data,'avg_reviews':avg_reviews})

# Uesr Dashboard
def my_dashboard(request):
    user=request.user
    form=CustomerForm(instance=user)

    if request.method=='POST':
        form = CustomerForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()

    context={'form':form}
    return render(request,'user/dashboard.html', context)

# My Orders
def my_orders(request):
    orders=CartOrder.objects.filter(user=request.user).order_by('-id')
    return render(request,'user/orders.html',{'orders':orders})

# Order Detail
def my_order_items(request,id):
    order=CartOrder.objects.get(pk=id)
    orderitems=CartOrderItems.objects.filter(order=order).order_by('-id')
    return render(request,'user/order-items.html',{'orderitems':orderitems})

# Wishlist
def add_wishlist(request):
    pid=request.GET['product']
    product=Product.objects.get(pk=pid)
    data={}
    checkw=Wishlist.objects.filter(product=product,user=request.user).count()
    if checkw > 0:
        data={
            'bool':False
        }
    else:
        wishlist=Wishlist.objects.create(
        product=product,
        user=request.user
        )
    data={
            'bool':True
        }
    return JsonResponse(data)

# My Wishlist
def my_wishlist(request):
	wlist=Wishlist.objects.filter(user=request.user).order_by('-id')
	return render(request, 'user/wishlist.html',{'wlist':wlist})

# Delete Wishlist
def delete_wishlist(request,id):
    wishlist=Wishlist.objects.get(pk=id)
    wishlist.delete()
    return redirect('my_wishlist')

# My Reviews
def my_reviews(request):
	reviews=ProductReview.objects.filter(user=request.user).order_by('-id')
	return render(request, 'user/reviews.html',{'reviews':reviews})

# AddressBook
def my_addressbook(request):
	addbook=UserAddressBook.objects.filter(user=request.user).order_by('-id')
	return render(request, 'user/addressbook.html',{'addbook':addbook})

# Save address book
def save_address(request):
    if request.method=='POST':
        form=AddressBookForm(request.POST)
        if form.is_valid():
            saveForm=form.save(commit=False)
            saveForm.user=request.user
            if 'status' in request.POST:
                UserAddressBook.objects.update(status=False)
            saveForm.save()
            messages.success(request, "Address was added successfully")
    form=AddressBookForm
    return render(request, 'user/add-address.html',{'form':form,'message':messages})

# Activate selected address
def activate_address(request):
    a_id=str(request.GET['id'])
    UserAddressBook.objects.update(status=False)
    UserAddressBook.objects.filter(id=a_id).update(status=True)
    return JsonResponse({'bool':True})

# Edit Profile
def edit_profile(request):
    if request.method=='POST':
        form=ProfileForm(request.POST,instance=request.user)
        if form.is_valid(): 
            form.save()
            messages.success(request, "Profile was updated")
    form=ProfileForm(instance=request.user)
    return render(request, 'user/edit-profile.html',{'form':form,'message':messages})

# Update address book
def update_address(request, id):
    address=UserAddressBook.objects.get(pk=id)
    if request.method=='POST':
        form=AddressBookForm(request.POST, instance=address)
        if form.is_valid():
            saveForm=form.save(commit=False)
            saveForm.user=request.user
            if 'status' in request.POST: 
                UserAddressBook.objects.update(status=False)
            saveForm.save()
            messages.success(request, "Address was updated successfully")
    form=AddressBookForm(instance=address)
    return render(request, 'user/update-address.html',{'form':form,'message':messages})

# Delete address book
def delete_address(request, id):
    address=UserAddressBook.objects.get(pk=id)
    address.delete()
    return redirect('my-addressbook')

# Contact Us
def contact(request):
    if request.method == "POST":
        username = request.POST['username']
        ph_number = request.POST['ph_number']
        Email = request.POST['Email']
        msg = request.POST['msg']
        
        # send an email 
        send_mail(
            username, # subject
            msg, # message
            Email, # from email
            ['wailik1804@gmail.com'], # to email

        )
        return render(request, 'footer/contact.html', {'username': username})

    else:
        return render(request, 'footer/contact.html', {})

# About Us
def about(request):
    return render(request, 'footer/about.html', {})

