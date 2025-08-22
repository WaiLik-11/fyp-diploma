from .models import Product, ProductAttribute
from django.db.models import Min, Max

def get_filters(requewst):
    cats = Product.objects.all().distinct().values('category__title', 'category__id')
    brands = Product.objects.all().distinct().values('brand__title', 'brand__id')
    flavours = ProductAttribute.objects.all().distinct().values('flavour__title', 'flavour__id')
    sizes = ProductAttribute.objects.all().distinct().values('size__title', 'size__id')
    minMaxPrice = ProductAttribute.objects.all().aggregate(Min('price'),Max('price'))
    data = {
        'cats':cats,
        'brands':brands,
        'flavours':flavours,
        'sizes':sizes,
        'minMaxPrice': minMaxPrice,
    }
    return data