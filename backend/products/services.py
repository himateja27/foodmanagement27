from django.db.models import Q

from .models import Food


def filter_foods(params):
    queryset = Food.objects.filter(is_available=True)
    search = (params.get('search') or params.get('q') or '').strip()
    category = (params.get('category') or '').strip()
    restaurant = params.get('restaurant')
    food_type = (params.get('food_type') or params.get('type') or '').strip().upper().replace('-', '_')
    if search:
        queryset = queryset.filter(Q(name__icontains=search) | Q(description__icontains=search) | Q(ingredients__icontains=search))
    if category:
        queryset = queryset.filter(category__iexact=category)
    if restaurant:
        try:
            queryset = queryset.filter(restaurant_id=int(restaurant))
        except (TypeError, ValueError):
            pass
    if food_type in Food.FoodType.values:
        queryset = queryset.filter(food_type=food_type)
    for parameter, lookup in (('max_price', 'price__lte'), ('min_price', 'price__gte'), ('minimum_rating', 'rating__gte'), ('min_rating', 'rating__gte')):
        try:
            if params.get(parameter) not in (None, ''):
                queryset = queryset.filter(**{lookup: float(params[parameter])})
        except (TypeError, ValueError):
            continue
    ordering = params.get('sort') or params.get('ordering')
    sort_map = {'low': 'price', 'price': 'price', 'high': '-price', 'rating': '-rating', 'popular': '-rating', 'price_desc': '-price'}
    return queryset.order_by(sort_map.get(ordering, '-rating'))
