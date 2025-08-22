from django.db import models
from django.db.models.deletion import CASCADE
from django.db.models.expressions import F
from django.utils.html import mark_safe
from django.contrib.auth.models import User

#Banner
class Banner(models.Model):
    img = models.ImageField(upload_to = "banner_imgs/")
    alt_text = models.CharField(max_length=300)

    class Meta:
        verbose_name_plural = '1. Banners'

    def image_tag(self):
        return mark_safe('<img src = "%s" width="100" />' %(self.img.url))

    def __str__(self):
        return self.alt_text

# Category
class Category(models.Model):
    title = models.CharField(max_length=100)
    image = models.ImageField(upload_to="cat_imgs/")

    class Meta:
        verbose_name_plural = '2. Categories'

    def image_tag(self):
        return mark_safe('<img src = "%s" width="50" height="50" />' %(self.image.url))

    def __str__(self):
        return self.title 

# Brand
class Brand(models.Model):
    title = models.CharField(max_length=100)
    image = models.ImageField(upload_to="brand_imgs/")

    class Meta:
        verbose_name_plural = '3. Brands'

    def image_tag(self):
        return mark_safe('<img src = "%s" width="50" height="50" />' %(self.image.url))

    def __str__(self):
        return self.title  

#Flavour
class Flavour(models.Model):
    title = models.CharField(max_length=100)
    flavour_code = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = '4. Flavour'

    def __str__(self):
        return self.title 

#Size
class Size(models.Model):
    title = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = '5. Sizes'

    def __str__(self):
        return self.title 

# Product Model
class Product(models.Model):
    title = models.CharField(max_length=200)
    slug = models.CharField(max_length=400)
    detail = models.TextField()
    specs = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE)
    size = models.ForeignKey(Size, on_delete=models.CASCADE)
    flavour = models.ForeignKey(Flavour, on_delete=models.CASCADE)
    status = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = '6. Products'
    
    def __str__(self):
        return self.title 

# Product Attribute 
class ProductAttribute(models.Model):
     product=models.ForeignKey(Product, on_delete=models.CASCADE)
     flavour=models.ForeignKey(Flavour, on_delete=models.CASCADE)   
     size=models.ForeignKey(Size, on_delete=models.CASCADE)
     price=models.PositiveIntegerField(default=0)
     image=models.ImageField(upload_to = "product_imgs/",null=True)

     class Meta:
        verbose_name_plural = '7. Product Attributes'

     def __str__(self):
         return self.product.title
    
     def image_tag(self):
        return mark_safe('<img src = "%s" width="50" height="50" />' %(self.image.url))

# Order
status_choice=(
    ('In Process','In Process'),
    ('Shipped','Shipped'),
    ('Out for delivery','Out for Delivery'),
    ('Delivered','Delivered'), 
)

payment_choice=(
    ('Paid','Paid'),
    ('Not Paid','Not Paid')
)
class CartOrder(models.Model):
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    total_amt=models.FloatField()
    paid_status=models.CharField(choices=payment_choice,default='Paid',max_length=150)
    order_dt=models.DateTimeField(auto_now_add=True)
    order_status=models.CharField(choices=status_choice,default='Process',max_length=150)

    class Meta:
        verbose_name_plural = '8. Orders'

# OrderItems
class CartOrderItems(models.Model):
    order=models.ForeignKey(CartOrder, on_delete=models.CASCADE)
    invoice_no=models.CharField(max_length=150)
    item=models.CharField(max_length=150)
    image=models.CharField(max_length=200)
    qty=models.IntegerField()
    price=models.FloatField()
    total=models.FloatField()

    class Meta:
        verbose_name_plural = '9. Order Items'

    def image_tag(self):
        return mark_safe('<img src = "/media/%s" width="50" height="50" />' %(self.image))

# Product Review 
RATING=(
    (1,'1'),
    (2,'2'),
    (3,'3'),
    (4,'4'),
    (5,'5'),
)
class ProductReview(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    review_text=models.TextField()
    review_rating=models.CharField(choices=RATING,max_length=150)

    class Meta:
        verbose_name_plural = 'Reviews'

    def get_review_rating(self):
        return self.review_rating

# WishList
class Wishlist(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = 'Wishlist / Favourites'

# AddressBook 
class UserAddressBook(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    mobile=models.CharField(max_length=30, null=True)
    address=models.TextField()
    status=models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = 'Address Book'

# Profile
class Profile(models.Model):
    user = models.OneToOneField(User,null=True, blank=True, on_delete=CASCADE)
    profile_pic = models.ImageField(default="profile1.png", null= True, blank=True, upload_to = "profile/")
    
    def __str__(self):
        return str(self.user)

    class Meta:
        verbose_name_plural = 'User Profile'