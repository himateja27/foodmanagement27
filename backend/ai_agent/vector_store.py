import hashlib
import re

import numpy as np
from django.db import transaction

from products.models import Food

from .models import VectorDocument

DIMENSIONS = 384


def embed_text(text):
    vector = np.zeros(DIMENSIONS, dtype=np.float32)
    for token in re.findall(r'[a-z0-9]+', text.lower()):
        digest = hashlib.sha256(token.encode()).digest()
        index = int.from_bytes(digest[:4], 'big') % DIMENSIONS
        vector[index] += 1 if digest[4] % 2 else -1
    norm = np.linalg.norm(vector)
    return (vector / norm).tolist() if norm else vector.tolist()


def food_document(food):
    food_type = 'vegetarian' if food.food_type == Food.FoodType.VEG else 'non-vegetarian'
    return f"{food.name}. {food.description} Category: {food.category}. Type: {food_type}. Price: {food.price} rupees. Rating: {food.rating}. Ingredients: {', '.join(food.ingredients)}."


def index_food(food):
    content = food_document(food)
    VectorDocument.objects.update_or_create(
        document_type='food', object_id=food.pk,
        defaults={'content': content, 'embedding': embed_text(content), 'metadata': {'food_id': food.pk, 'category': food.category, 'food_type': food.food_type}},
    )


def rebuild_food_index():
    with transaction.atomic():
        VectorDocument.objects.filter(document_type='food').delete()
        for food in Food.objects.filter(is_available=True):
            index_food(food)


def semantic_food_search(query, limit=8, category=None, food_type=None, max_price=None):
    if not VectorDocument.objects.filter(document_type='food').exists():
        rebuild_food_index()
    query_vector = np.asarray(embed_text(query), dtype=np.float32)
    ranked = []
    for document in VectorDocument.objects.filter(document_type='food'):
        food = Food.objects.filter(pk=document.object_id, is_available=True).first()
        if not food or (category and food.category.lower() != category.lower()) or (food_type and food.food_type != food_type) or (max_price and food.price > max_price):
            continue
        stored = np.asarray(document.embedding, dtype=np.float32)
        similarity = float(np.dot(query_vector, stored)) if stored.size == query_vector.size else 0
        ranked.append((similarity, food))
    ranked.sort(key=lambda entry: (entry[0], entry[1].rating), reverse=True)
    return [food for _, food in ranked[:limit]]
