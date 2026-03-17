"""Script to create an Excel file with sample product data for bulk upload.

This matches the `/api/v1/products/product-bulk-upload` expectations.
"""

from openpyxl import Workbook


PRODUCTS = [
    {
        "category_slug": "electronics",
        "name": "Wireless Headphones Pro",
        "sku": "ELEC-WHPRO-001",
        "description": "Noise-cancelling wireless headphones with 30h battery life.",
        "short_desc": "Noise-cancelling wireless headphones",
        "brand": "SoundPeak",
        "base_price": 129.99,
        "sale_price": 109.99,
        "cost_price": 80.00,
        "currency": "INR",
        "tax_rate": 18.0,
        "weight_grams": 260,
        "is_active": True,
        "is_featured": True,
        "image_url": "https://picsum.photos/seed/whpro/600/600",
        "stock": 50,
        "tags": '{"type":"audio","wireless":true}',
    },
    {
        "category_slug": "smartphones",
        "name": "Smartphone Max 12",
        "sku": "MOB-SMAX12-002",
        "description": "6.7-inch display, 128GB storage, fast charging.",
        "short_desc": "6.7-inch, 128GB, fast charging",
        "brand": "NovaPhone",
        "base_price": 699.00,
        "sale_price": 649.00,
        "cost_price": 520.00,
        "currency": "INR",
        "tax_rate": 18.0,
        "weight_grams": 205,
        "is_active": True,
        "is_featured": True,
        "image_url": "https://picsum.photos/seed/smax12/600/600",
        "stock": 30,
        "tags": '{"storage":"128GB","color":"black"}',
    },
    {
        "category_slug": "laptops",
        "name": "Ultrabook Air 14",
        "sku": "COMP-UBAIR14-003",
        "description": "Lightweight ultrabook with 16GB RAM and 512GB SSD.",
        "short_desc": "16GB/512GB lightweight ultrabook",
        "brand": "SkyCompute",
        "base_price": 999.00,
        "sale_price": "",
        "cost_price": 740.00,
        "currency": "INR",
        "tax_rate": 18.0,
        "weight_grams": 1200,
        "is_active": True,
        "is_featured": False,
        "image_url": "https://picsum.photos/seed/ubair14/600/600",
        "stock": 12,
        "tags": '{"ram":"16GB","ssd":"512GB"}',
    },
    {
        "category_slug": "tablets",
        "name": "Tablet Plus 11",
        "sku": "ELEC-TABP11-004",
        "description": "11-inch tablet with stylus support.",
        "short_desc": "11-inch tablet, stylus support",
        "brand": "TabWorks",
        "base_price": 399.00,
        "sale_price": 379.00,
        "cost_price": 280.00,
        "currency": "INR",
        "tax_rate": 18.0,
        "weight_grams": 480,
        "is_active": True,
        "is_featured": False,
        "image_url": "https://picsum.photos/seed/tabp11/600/600",
        "stock": 20,
        "tags": '{"screen":"11-inch"}',
    },
    {
        "category_slug": "mens-wear",
        "name": "Men's Classic Tee",
        "sku": "CLOT-MCTEE-005",
        "description": "100% cotton t-shirt with regular fit.",
        "short_desc": "Cotton tee, regular fit",
        "brand": "UrbanWear",
        "base_price": 19.99,
        "sale_price": 14.99,
        "cost_price": 8.00,
        "currency": "INR",
        "tax_rate": 5.0,
        "weight_grams": 180,
        "is_active": True,
        "is_featured": True,
        "image_url": "https://picsum.photos/seed/mctee/600/600",
        "stock": 120,
        "tags": '{"material":"cotton"}',
    },
    {
        "category_slug": "womens-wear",
        "name": "Women's Summer Dress",
        "sku": "CLOT-WSDR-006",
        "description": "Lightweight dress for summer wear.",
        "short_desc": "Lightweight summer dress",
        "brand": "BloomStyle",
        "base_price": 49.99,
        "sale_price": 39.99,
        "cost_price": 24.00,
        "currency": "INR",
        "tax_rate": 5.0,
        "weight_grams": 300,
        "is_active": True,
        "is_featured": False,
        "image_url": "https://picsum.photos/seed/wsdr/600/600",
        "stock": 60,
        "tags": '{"season":"summer"}',
    },
    {
        "category_slug": "footwear",
        "name": "Running Shoes Sprint",
        "sku": "CLOT-RSHOE-007",
        "description": "Cushioned running shoes for daily training.",
        "short_desc": "Cushioned running shoes",
        "brand": "StrideX",
        "base_price": 89.99,
        "sale_price": 79.99,
        "cost_price": 55.00,
        "currency": "INR",
        "tax_rate": 5.0,
        "weight_grams": 650,
        "is_active": True,
        "is_featured": True,
        "image_url": "https://picsum.photos/seed/rshoe/600/600",
        "stock": 40,
        "tags": '{"sport":"running"}',
    },
    {
        "category_slug": "furniture",
        "name": "Ergonomic Office Chair",
        "sku": "HOME-EOC-008",
        "description": "Adjustable ergonomic chair with lumbar support.",
        "short_desc": "Ergonomic chair with lumbar support",
        "brand": "HomeEase",
        "base_price": 159.00,
        "sale_price": 139.00,
        "cost_price": 95.00,
        "currency": "INR",
        "tax_rate": 12.0,
        "weight_grams": 12000,
        "is_active": True,
        "is_featured": False,
        "image_url": "https://picsum.photos/seed/eoc/600/600",
        "stock": 10,
        "tags": '{"room":"office"}',
    },
    {
        "category_slug": "kitchen-appliances",
        "name": "Blender 900W",
        "sku": "HOME-BL900-009",
        "description": "900W blender with 3 speed settings.",
        "short_desc": "900W blender, 3 speeds",
        "brand": "KitchenPro",
        "base_price": 59.00,
        "sale_price": 49.00,
        "cost_price": 32.00,
        "currency": "INR",
        "tax_rate": 12.0,
        "weight_grams": 2200,
        "is_active": True,
        "is_featured": False,
        "image_url": "https://picsum.photos/seed/bl900/600/600",
        "stock": 25,
        "tags": '{"power":"900W"}',
    },
    {
        "category_slug": "fiction-books",
        "name": "The Lost City (Paperback)",
        "sku": "BOOK-TLC-010",
        "description": "Adventure novel set in a mysterious ancient city.",
        "short_desc": "Adventure novel (paperback)",
        "brand": "PageTurner",
        "base_price": 12.99,
        "sale_price": "",
        "cost_price": 4.50,
        "currency": "INR",
        "tax_rate": 0.0,
        "weight_grams": 320,
        "is_active": True,
        "is_featured": False,
        "image_url": "https://picsum.photos/seed/tlc/600/600",
        "stock": 200,
        "tags": '{"format":"paperback"}',
    },
]


def create_excel(output_path: str = "product_bulk_upload.xlsx") -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"

    # Headers supported by the backend bulk upload route
    headers = [
        "category_slug",
        "name",
        "sku",
        "description",
        "short_desc",
        "brand",
        "base_price",
        "sale_price",
        "cost_price",
        "currency",
        "tax_rate",
        "weight_grams",
        "is_active",
        "is_featured",
        "image_url",
        "stock",
        "tags",
    ]

    for col, header in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=header)

    for row_idx, product in enumerate(PRODUCTS, 2):
        for col_idx, header in enumerate(headers, 1):
            ws.cell(row=row_idx, column=col_idx, value=product.get(header))

    # Rough column widths for readability
    column_widths = {
        "A": 18,  # category_slug
        "B": 28,  # name
        "C": 20,  # sku
        "D": 60,  # description
        "E": 35,  # short_desc
        "F": 18,  # brand
        "G": 12,  # base_price
        "H": 12,  # sale_price
        "I": 12,  # cost_price
        "J": 10,  # currency
        "K": 10,  # tax_rate
        "L": 14,  # weight_grams
        "M": 10,  # is_active
        "N": 12,  # is_featured
        "O": 45,  # image_url
        "P": 10,  # stock
        "Q": 35,  # tags
    }
    for col_letter, width in column_widths.items():
        ws.column_dimensions[col_letter].width = width

    wb.save(output_path)
    print(f"Excel file created: {output_path}")
    print(f"Total products: {len(PRODUCTS)}")


if __name__ == "__main__":
    create_excel()

