# ========== КОНСТАНТЫ ==========
DEFAULT_CURRENCY = "USD"
TAX_RATE = 0.21

# Купоны
COUPON_SAVE10 = "SAVE10"
COUPON_SAVE20 = "SAVE20"
COUPON_VIP = "VIP"

# Скидки
DISCOUNT_SAVE10_RATE = 0.10
DISCOUNT_SAVE20_RATE = 0.20
DISCOUNT_SAVE20_MIN_AMOUNT = 200
DISCOUNT_SAVE20_FALLBACK_RATE = 0.05
DISCOUNT_VIP_AMOUNT = 50
DISCOUNT_VIP_MIN_AMOUNT = 100
DISCOUNT_VIP_FALLBACK = 10
# ================================


def parse_request(request: dict):
    """Извлекает данные из запроса"""
    user_id = request.get("user_id")
    items = request.get("items")
    coupon = request.get("coupon")
    currency = request.get("currency")
    return user_id, items, coupon, currency


def validate_request(user_id, items, currency):
    """Проверяет корректность входных данных"""
    if user_id is None:
        raise ValueError("user_id is required")
    if items is None:
        raise ValueError("items is required")
    if currency is None:
        currency = DEFAULT_CURRENCY
    
    if not isinstance(items, list):
        raise ValueError("items must be a list")
    if len(items) == 0:
        raise ValueError("items must not be empty")
    
    for item in items:
        if "price" not in item or "qty" not in item:
            raise ValueError("item must have price and qty")
        if item["price"] <= 0:
            raise ValueError("price must be positive")
        if item["qty"] <= 0:
            raise ValueError("qty must be positive")
    
    return currency


def calculate_subtotal(items):
    """Считает общую сумму без скидок"""
    subtotal = 0
    for item in items:
        subtotal += item["price"] * item["qty"]
    return subtotal


def calculate_discount(subtotal, coupon):
    """Вычисляет размер скидки по купону"""
    if not coupon:
        return 0
    
    if coupon == COUPON_SAVE10:
        return int(subtotal * DISCOUNT_SAVE10_RATE)
    
    if coupon == COUPON_SAVE20:
        if subtotal >= DISCOUNT_SAVE20_MIN_AMOUNT:
            return int(subtotal * DISCOUNT_SAVE20_RATE)
        else:
            return int(subtotal * DISCOUNT_SAVE20_FALLBACK_RATE)
    
    if coupon == COUPON_VIP:
        if subtotal >= DISCOUNT_VIP_MIN_AMOUNT:
            return DISCOUNT_VIP_AMOUNT
        else:
            return DISCOUNT_VIP_FALLBACK
    
    raise ValueError("unknown coupon")


def calculate_tax(amount):
    """Вычисляет налог"""
    return int(amount * TAX_RATE)


def generate_order_id(user_id, items_count):
    """Генерирует ID заказа"""
    return f"{user_id}-{items_count}-X"


def process_checkout(request: dict) -> dict:
    """Основная функция обработки заказа"""
    # 1. Извлекаем данные
    user_id, items, coupon, currency = parse_request(request)
    
    # 2. Проверяем корректность
    currency = validate_request(user_id, items, currency)
    
    # 3. Считаем сумму
    subtotal = calculate_subtotal(items)
    
    # 4. Применяем скидку
    discount = calculate_discount(subtotal, coupon)
    total_after_discount = max(0, subtotal - discount)
    
    # 5. Считаем налог и итог
    tax = calculate_tax(total_after_discount)
    total = total_after_discount + tax
    
    # 6. Генерируем ID
    order_id = generate_order_id(user_id, len(items))
    
    # 7. Возвращаем результат
    return {
        "order_id": order_id,
        "user_id": user_id,
        "currency": currency,
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total,
        "items_count": len(items),
    }