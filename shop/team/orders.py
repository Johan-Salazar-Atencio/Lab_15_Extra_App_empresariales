"""TUS pedidos (tarea 2). El servidor decide el precio; cada pedido es solo de su dueño."""
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Order, OrderItem, Product
from shop.serializers import order_dict

MAX_QUANTITY = 20


def _is_int(value):
    # bool is a subclass of int: True would pass as 1.
    return isinstance(value, int) and not isinstance(value, bool)


def parse_items(data):
    """Validate the shape of the body and return [(product_id, quantity)]. Only id and quantity are read."""
    raw = data.get("items") if hasattr(data, "get") else None
    if not isinstance(raw, list) or not raw:
        raise ValidationError({"items": "debe ser una lista no vacía"})
    items = []
    for item in raw:
        if not isinstance(item, dict) or not _is_int(item.get("product")) or not _is_int(item.get("quantity")):
            raise ValidationError({"items": "cada ítem necesita product y quantity enteros"})
        if not 1 <= item["quantity"] <= MAX_QUANTITY:
            raise ValidationError({"items": f"quantity debe estar entre 1 y {MAX_QUANTITY}"})
        items.append((item["product"], item["quantity"]))
    return items


class OrderListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(owner=request.user).prefetch_related("items").order_by("id")
        return Response([order_dict(o) for o in orders])

    def post(self, request):
        # Any "price" or "total" the client sends is ignored: unit_price comes from Product.price.
        items = parse_items(request.data)
        # atomic: if one item fails, the ValidationError rolls back the order, the items and the stock.
        with transaction.atomic():
            order = Order.objects.create(owner=request.user)
            total = Decimal("0")
            for product_id, quantity in items:
                # Read the product again for each item so a repeated product counts the stock already taken.
                product = Product.objects.select_for_update().filter(pk=product_id, is_active=True).first()
                if product is None:
                    raise ValidationError({"items": f"el producto {product_id} no existe o está retirado"})
                if product.stock < quantity:
                    raise ValidationError({"items": f"no hay stock suficiente de «{product.name}»"})
                OrderItem.objects.create(order=order, product=product, quantity=quantity, unit_price=product.price)
                product.stock -= quantity
                product.save(update_fields=["stock"])
                total += product.price * quantity
            order.total = total
            order.save(update_fields=["total"])
        return Response(order_dict(order), status=status.HTTP_201_CREATED)


class OrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        # Filter by owner in the same query: someone else's order looks exactly like a missing one (404).
        order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk, owner=request.user)
        return Response(order_dict(order))
