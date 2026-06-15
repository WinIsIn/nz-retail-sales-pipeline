"""
Generate realistic NZ retail transaction data for FreshMart NZ.
Produces 3 CSV files in data/raw/: transactions.csv, products.csv, stores.csv
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# STORES (8 rows)
# ---------------------------------------------------------------------------

STORES = [
    ("FM001", "FreshMart Auckland Central", "Auckland", "North Island", "Large", 2008, True, True),
    ("FM002", "FreshMart Auckland North", "Auckland", "North Island", "Medium", 2012, True, False),
    ("FM003", "FreshMart Auckland South", "Auckland", "North Island", "Large", 2010, False, True),
    ("FM004", "FreshMart Wellington CBD", "Wellington", "North Island", "Medium", 2009, True, True),
    ("FM005", "FreshMart Wellington East", "Wellington", "North Island", "Small", 2015, False, False),
    ("FM006", "FreshMart Christchurch Central", "Christchurch", "South Island", "Large", 2011, True, True),
    ("FM007", "FreshMart Christchurch South", "Christchurch", "South Island", "Medium", 2016, False, False),
    ("FM008", "FreshMart Hamilton", "Hamilton", "North Island", "Medium", 2013, True, False),
]

STORE_COLS = [
    "store_id", "store_name", "city", "region",
    "store_size", "opening_year", "has_cafe", "has_pharmacy",
]


def build_stores() -> pd.DataFrame:
    df = pd.DataFrame(STORES, columns=STORE_COLS)
    df["has_cafe"] = df["has_cafe"].astype(bool)
    df["has_pharmacy"] = df["has_pharmacy"].astype(bool)
    return df


# ---------------------------------------------------------------------------
# PRODUCTS (150 rows)
# ---------------------------------------------------------------------------

CATEGORIES = {
    "Fresh Produce": {
        "subcategories": ["Fruit", "Vegetables", "Herbs & Salads"],
        "price_range": (0.99, 12.99),
        "cost_margin": 0.30,
        "organic_rate": 0.25,
        "suppliers": ["NZ Fresh Co", "South Island Growers", "Waikato Produce"],
        "count": 30,
    },
    "Dairy": {
        "subcategories": ["Milk", "Cheese", "Yoghurt", "Butter & Cream"],
        "price_range": (1.99, 14.99),
        "cost_margin": 0.28,
        "organic_rate": 0.15,
        "suppliers": ["Fonterra", "Lewis Road Creamery", "Kapiti Cheese"],
        "count": 20,
    },
    "Meat & Seafood": {
        "subcategories": ["Beef", "Lamb", "Chicken", "Pork", "Seafood"],
        "price_range": (5.99, 34.99),
        "cost_margin": 0.35,
        "organic_rate": 0.10,
        "suppliers": ["Silver Fern Farms", "Sanford Seafood", "Tegel Foods"],
        "count": 20,
    },
    "Bakery": {
        "subcategories": ["Bread", "Pastries", "Cakes & Muffins"],
        "price_range": (1.99, 12.99),
        "cost_margin": 0.45,
        "organic_rate": 0.08,
        "suppliers": ["Bakers Maison", "Quality Bakers", "In-House Bakery"],
        "count": 15,
    },
    "Pantry": {
        "subcategories": ["Canned Goods", "Pasta & Rice", "Sauces & Condiments", "Snacks", "Cereal"],
        "price_range": (1.49, 18.99),
        "cost_margin": 0.40,
        "organic_rate": 0.05,
        "suppliers": ["Heinz Wattie's", "Sanitarium", "Bluebird Foods"],
        "count": 25,
    },
    "Beverages": {
        "subcategories": ["Juice", "Soft Drinks", "Water", "Coffee & Tea"],
        "price_range": (1.79, 22.99),
        "cost_margin": 0.38,
        "organic_rate": 0.05,
        "suppliers": ["Frucor", "Coca-Cola NZ", "Harney & Sons"],
        "count": 15,
    },
    "Frozen": {
        "subcategories": ["Frozen Meals", "Ice Cream", "Frozen Vegetables", "Frozen Seafood"],
        "price_range": (2.99, 18.99),
        "cost_margin": 0.33,
        "organic_rate": 0.05,
        "suppliers": ["McCain Foods", "Peters Ice Cream", "Simplot"],
        "count": 15,
    },
    "Health & Beauty": {
        "subcategories": ["Vitamins", "Skincare", "Hair Care", "Personal Care"],
        "price_range": (3.99, 39.99),
        "cost_margin": 0.50,
        "organic_rate": 0.12,
        "suppliers": ["Comvita", "EcoStore", "Revlon NZ"],
        "count": 10,
    },
}

PRODUCT_NAME_TEMPLATES = {
    "Fresh Produce": [
        "NZ Braeburn Apples", "Organic Spinach", "Loose Bananas", "Cherry Tomatoes",
        "Avocado", "Baby Cos Lettuce", "Sweet Potato", "Courgette", "Red Capsicum",
        "Blueberries Punnet", "NZ Strawberries", "Broccoli Head", "Cucumber",
        "White Onion Bag", "Garlic Bulb", "Fresh Ginger", "NZ Kiwifruit",
        "Mandarins Bag", "Salad Mix", "Spring Onions", "Pumpkin Half",
        "Cauliflower", "Green Beans", "Mixed Herbs Pot", "Fennel Bulb",
        "Silverbeet Bunch", "Leek", "Beetroot", "Corn on Cob", "Asparagus",
    ],
    "Dairy": [
        "Anchor Blue Top Milk 2L", "Pams Standard Milk 2L", "Lewis Road Chocolate Milk",
        "Kapiti Aged Cheddar", "Mainland Edam Block", "Cream Cheese", "Brie Wedge",
        "Anchor Greek Yoghurt", "Fonterra Trim Milk 1L", "Fresh Cream 300ml",
        "Butter Unsalted 500g", "Lite Blue Milk 2L", "Colby Cheese Block",
        "Sour Cream", "Mascarpone", "Gouda Sliced", "Parmesan Grated",
        "Acidophilus Milk", "Cottage Cheese", "Double Cream",
    ],
    "Meat & Seafood": [
        "NZ Beef Mince 500g", "Lamb Shoulder Roast", "Chicken Breast Fillets",
        "Pork Belly Strips", "Salmon Fillet", "NZ Lamb Chops", "Beef Rump Steak",
        "Chicken Drumsticks", "Green Shell Mussels", "Beef Short Ribs",
        "Whole Chicken", "Prawns Cooked 400g", "Pork Sausages", "Lamb Rack",
        "Snapper Fillet", "Beef Sirloin", "Chicken Thighs", "Hoki Fillet",
        "Free Range Bacon", "Venison Medallions",
    ],
    "Bakery": [
        "Vogels Original Toast", "Tip Top Multigrain", "Sourdough Loaf",
        "Croissants 4pk", "Blueberry Muffins 4pk", "Ciabatta Roll 4pk",
        "Pita Bread 6pk", "Banana Bread Loaf", "Gluten Free Bread",
        "Rye Bread Loaf", "Bagels 4pk", "Chocolate Eclair", "Iced Finger Bun",
        "Focaccia Herb", "Lemon Drizzle Cake",
    ],
    "Pantry": [
        "Wattie's Canned Tomatoes", "Pams Basmati Rice 2kg", "Barilla Spaghetti",
        "Eta Ripple Chips", "Bluebird Original Chips", "Sanitarium Weet-Bix",
        "Hubbards Muesli", "Baked Beans in Sauce", "Heinz Tomato Ketchup",
        "Soy Sauce 500ml", "Olive Oil 750ml", "Pams Flour 1.5kg",
        "Coconut Cream 400ml", "Diced Tomatoes Can", "Peanut Butter Smooth",
        "Marmite 400g", "Honey 500g", "Maple Syrup", "Pasta Sauce Jar",
        "Cornflakes 500g", "Rolled Oats 1kg", "Chilli Sauce", "Chicken Stock",
        "Vinegar White", "Baking Powder",
    ],
    "Beverages": [
        "Coca-Cola 1.5L", "Sprite 1.5L", "L&P 1.5L", "Lift Plus Energy Can",
        "Charlie's Orange Juice", "Nudie Juice 1L", "Still Water 1.5L",
        "Sparkling Water 1.5L", "Moccona Instant Coffee", "Twinings Earl Grey",
        "Powerade Blue", "V Energy Drink", "Vitaminwater", "Pump Water",
        "Flat White Coffee Pods",
    ],
    "Frozen": [
        "McCain Oven Fries", "Ben & Jerry's Cookie Dough", "Peters Boysenberry Ice Cream",
        "Birds Eye Peas 1kg", "Lean Cuisine Meal", "Frozen Mixed Veg 1kg",
        "Calamari Rings Frozen", "Edgell Corn Cobs", "Pizza Supreme Frozen",
        "Frozen Prawns 500g", "Hash Browns 750g", "Chicken Nuggets 1kg",
        "Spinach Frozen", "Spring Rolls 20pk", "Boysenberries Frozen 500g",
    ],
    "Health & Beauty": [
        "Comvita Manuka Honey UMF15+", "EcoStore Hand Wash", "Nivea Body Lotion",
        "Pantene Shampoo", "Head & Shoulders", "Colgate Toothpaste",
        "Oral-B Toothbrush", "Band-Aid Variety", "Panadol 20pk", "Sunscreen SPF50",
    ],
}


def build_products() -> pd.DataFrame:
    rows = []
    pid = 1
    for category, meta in CATEGORIES.items():
        names = PRODUCT_NAME_TEMPLATES[category]
        for i in range(meta["count"]):
            name = names[i % len(names)]
            if i >= len(names):
                name = f"{name} Variant {i - len(names) + 2}"
            subcategory = meta["subcategories"][i % len(meta["subcategories"])]
            supplier = meta["suppliers"][i % len(meta["suppliers"])]
            unit_price = round(random.uniform(*meta["price_range"]), 2)
            unit_cost = round(unit_price * (1 - meta["cost_margin"]) * random.uniform(0.85, 1.15), 2)
            unit_cost = min(unit_cost, unit_price * 0.95)
            is_organic = random.random() < meta["organic_rate"]
            rows.append({
                "product_id": f"P{pid:03d}",
                "product_name": name,
                "category": category,
                "subcategory": subcategory,
                "supplier": supplier,
                "unit_cost": unit_cost,
                "unit_price": unit_price,
                "is_organic": is_organic,
            })
            pid += 1
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# TRANSACTIONS (10,000 rows)
# ---------------------------------------------------------------------------

# Auckland stores get ~40% of revenue weight
STORE_WEIGHTS = {
    "FM001": 0.17,
    "FM002": 0.12,
    "FM003": 0.11,
    "FM004": 0.13,
    "FM005": 0.07,
    "FM006": 0.15,
    "FM007": 0.10,
    "FM008": 0.15,
}

PAYMENT_METHODS = ["EFTPOS", "Credit", "Cash", "Scan&Go"]
PAYMENT_WEIGHTS = [0.50, 0.30, 0.10, 0.10]
DISCOUNT_OPTIONS = [0, 0, 0, 0, 5, 5, 10, 15, 20]  # weighted toward 0


def weighted_date(start: datetime, end: datetime) -> datetime:
    """Return a random date between start and end, weighted toward weekends and December."""
    delta_days = (end - start).days
    date = start + timedelta(days=random.randint(0, delta_days))
    # re-sample up to 3 times to apply weighting
    for _ in range(3):
        candidate = start + timedelta(days=random.randint(0, delta_days))
        weekday = candidate.weekday()
        is_weekend = weekday >= 5
        is_december = candidate.month == 12
        # accept candidate with higher probability for desired dates
        accept_prob = 1.0
        if is_weekend:
            accept_prob += 0.35
        if is_december:
            accept_prob += 0.30
        if random.random() < accept_prob / (1 + accept_prob):
            date = candidate
            break
    return date


def build_transactions(products: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    end_date = datetime(2024, 12, 31)
    start_date = end_date - timedelta(days=365)

    store_ids = list(STORE_WEIGHTS.keys())
    store_wts = list(STORE_WEIGHTS.values())
    product_ids = products["product_id"].tolist()

    # Category-based purchase probability (Fresh Produce & Dairy highest)
    cat_of_product = products.set_index("product_id")["category"].to_dict()
    price_of_product = products.set_index("product_id")["unit_price"].to_dict()

    CAT_WEIGHT = {
        "Fresh Produce": 3.0,
        "Dairy": 2.5,
        "Meat & Seafood": 1.8,
        "Bakery": 1.5,
        "Pantry": 2.0,
        "Beverages": 1.7,
        "Frozen": 1.2,
        "Health & Beauty": 0.8,
    }
    prod_weights = [CAT_WEIGHT.get(cat_of_product[p], 1.0) for p in product_ids]
    total_w = sum(prod_weights)
    prod_weights = [w / total_w for w in prod_weights]

    rows = []
    for i in range(1, 10001):
        date = weighted_date(start_date, end_date)
        store_id = random.choices(store_ids, weights=store_wts)[0]
        customer_id = f"C{random.randint(1, 2000):04d}"
        product_id = random.choices(product_ids, weights=prod_weights)[0]
        quantity = random.randint(1, 12)
        unit_price = price_of_product[product_id]
        discount_pct = random.choice(DISCOUNT_OPTIONS)
        payment = random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS)[0]

        # Returns: 3%, spike in January
        return_prob = 0.03
        if date.month == 1:
            return_prob = 0.06
        is_return = random.random() < return_prob

        rows.append({
            "transaction_id": f"TXN{i:06d}",
            "date": date.strftime("%Y-%m-%d"),
            "store_id": store_id,
            "customer_id": customer_id,
            "product_id": product_id,
            "quantity": quantity,
            "unit_price": unit_price,
            "discount_pct": discount_pct,
            "payment_method": payment,
            "is_return": is_return,
        })

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    print("Generating FreshMart NZ raw data...")

    stores = build_stores()
    stores_path = os.path.join(RAW_DIR, "stores.csv")
    stores.to_csv(stores_path, index=False)
    print(f"  stores.csv          → {len(stores)} rows")

    products = build_products()
    products_path = os.path.join(RAW_DIR, "products.csv")
    products.to_csv(products_path, index=False)
    print(f"  products.csv        → {len(products)} rows")

    transactions = build_transactions(products, stores)
    txn_path = os.path.join(RAW_DIR, "transactions.csv")
    transactions.to_csv(txn_path, index=False)
    print(f"  transactions.csv    → {len(transactions)} rows")

    print(f"\nRaw data written to: {os.path.abspath(RAW_DIR)}")
    print("Done.")


if __name__ == "__main__":
    main()
