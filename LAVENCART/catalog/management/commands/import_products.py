
import requests
from decimal import Decimal
from django.core.management.base import BaseCommand
from catalog.models import Product


class Command(BaseCommand):
    help = "Import sample products from DummyJSON API"

    def handle(self, *args, **kwargs):
        url = "https://dummyjson.com/products?limit=0"

        try:
            response = requests.get(url, timeout=20)
            response.raise_for_status()
            data = response.json()

        except requests.RequestException as error:
            self.stdout.write(self.style.ERROR(f"API error: {error}"))
            return

        category_map = {
            "beauty": "Beauty",
            "fragrances": "Beauty",
            "skin-care": "Beauty",
            "smartphones": "Electronics",
            "laptops": "Electronics",
            "tablets": "Electronics",
            "mobile-accessories": "Electronics",
            "mens-shirts": "Fashion",
            "mens-shoes": "Fashion",
            "mens-watches": "Fashion",
            "womens-bags": "Fashion",
            "womens-dresses": "Fashion",
            "womens-jewellery": "Fashion",
            "womens-shoes": "Fashion",
            "womens-watches": "Fashion",
            "tops": "Fashion",
            "furniture": "Home & Living",
            "home-decoration": "Home & Living",
            "kitchen-accessories": "Home & Living",
        }

        imported = 0
        skipped = 0

        for item in data.get("products", []):
            category = category_map.get(item.get("category"))

            if not category:
                skipped += 1
                continue

            name = item.get("title", "Unnamed Product")

            if Product.objects.filter(name=name).exists():
                skipped += 1
                continue

            Product.objects.create(
                name=name,
                category=category,
                description=item.get("description", ""),
                price=Decimal(str(item.get("price", 0))) * Decimal("85"),
                image_url=item.get("thumbnail", ""),
                stock=item.get("stock", 0),
                is_featured=False,
            )

            imported += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Import complete! Added: {imported}, Skipped: {skipped}"
            )
        )
