"""Script to create Excel file with dummy category data for bulk upload."""

from openpyxl import Workbook

# Category data with hierarchical structure (20+ entries)
categories = [
    # Electronics (Parent Category)
    {"id": 1, "parent_id": None, "name": "Electronics", "slug": "electronics", 
     "description": "Electronic devices and accessories", "image_url": None, 
     "is_active": True, "sort_order": 1},
    
    # Electronics Subcategories
    {"id": 2, "parent_id": 1, "name": "Smartphones", "slug": "smartphones", 
     "description": "Latest smartphones and mobile devices", "image_url": None, 
     "is_active": True, "sort_order": 1},
    {"id": 3, "parent_id": 1, "name": "Laptops", "slug": "laptops", 
     "description": "Laptops for work, gaming, and everyday use", "image_url": None, 
     "is_active": True, "sort_order": 2},
    {"id": 4, "parent_id": 1, "name": "Tablets", "slug": "tablets", 
     "description": "Tablets and e-readers", "image_url": None, 
     "is_active": True, "sort_order": 3},
    {"id": 5, "parent_id": 1, "name": "Audio Devices", "slug": "audio-devices", 
     "description": "Headphones, earbuds, and speakers", "image_url": None, 
     "is_active": True, "sort_order": 4},
    
    # Clothing (Parent Category)
    {"id": 6, "parent_id": None, "name": "Clothing", "slug": "clothing", 
     "description": "Fashion and apparel for all", "image_url": None, 
     "is_active": True, "sort_order": 2},
    
    # Clothing Subcategories
    {"id": 7, "parent_id": 6, "name": "Men's Wear", "slug": "mens-wear", 
     "description": "Clothing and accessories for men", "image_url": None, 
     "is_active": True, "sort_order": 1},
    {"id": 8, "parent_id": 6, "name": "Women's Wear", "slug": "womens-wear", 
     "description": "Clothing and accessories for women", "image_url": None, 
     "is_active": True, "sort_order": 2},
    {"id": 9, "parent_id": 6, "name": "Kids' Wear", "slug": "kids-wear", 
     "description": "Clothing for children of all ages", "image_url": None, 
     "is_active": True, "sort_order": 3},
    {"id": 10, "parent_id": 6, "name": "Footwear", "slug": "footwear", 
     "description": "Shoes, sandals, and boots for everyone", "image_url": None, 
     "is_active": True, "sort_order": 4},
    
    # Home & Garden (Parent Category)
    {"id": 11, "parent_id": None, "name": "Home & Garden", "slug": "home-garden", 
     "description": "Everything for your home and garden", "image_url": None, 
     "is_active": True, "sort_order": 3},
    
    # Home & Garden Subcategories
    {"id": 12, "parent_id": 11, "name": "Furniture", "slug": "furniture", 
     "description": "Home and office furniture", "image_url": None, 
     "is_active": True, "sort_order": 1},
    {"id": 13, "parent_id": 11, "name": "Kitchen Appliances", "slug": "kitchen-appliances", 
     "description": "Appliances and tools for your kitchen", "image_url": None, 
     "is_active": True, "sort_order": 2},
    {"id": 14, "parent_id": 11, "name": "Garden Tools", "slug": "garden-tools", 
     "description": "Tools and equipment for gardening", "image_url": None, 
     "is_active": True, "sort_order": 3},
    {"id": 15, "parent_id": 11, "name": "Home Decor", "slug": "home-decor", 
     "description": "Decorative items for your home", "image_url": None, 
     "is_active": True, "sort_order": 4},
    
    # Sports & Outdoors (Parent Category)
    {"id": 16, "parent_id": None, "name": "Sports & Outdoors", "slug": "sports-outdoors", 
     "description": "Sports equipment and outdoor gear", "image_url": None, 
     "is_active": True, "sort_order": 4},
    
    # Sports & Outdoors Subcategories
    {"id": 17, "parent_id": 16, "name": "Fitness Equipment", "slug": "fitness-equipment", 
     "description": "Gym and fitness equipment", "image_url": None, 
     "is_active": True, "sort_order": 1},
    {"id": 18, "parent_id": 16, "name": "Camping Gear", "slug": "camping-gear", 
     "description": "Camping and hiking equipment", "image_url": None, 
     "is_active": True, "sort_order": 2},
    {"id": 19, "parent_id": 16, "name": "Sports Apparel", "slug": "sports-apparel", 
     "description": "Clothing for sports and activities", "image_url": None, 
     "is_active": True, "sort_order": 3},
    
    # Books & Media (Parent Category)
    {"id": 20, "parent_id": None, "name": "Books & Media", "slug": "books-media", 
     "description": "Books, movies, and music", "image_url": None, 
     "is_active": True, "sort_order": 5},
    
    # Books & Media Subcategories
    {"id": 21, "parent_id": 20, "name": "Fiction Books", "slug": "fiction-books", 
     "description": "Novels and fiction literature", "image_url": None, 
     "is_active": True, "sort_order": 1},
    {"id": 22, "parent_id": 20, "name": "Non-Fiction Books", "slug": "non-fiction-books", 
     "description": "Educational and informational books", "image_url": None, 
     "is_active": True, "sort_order": 2},
    {"id": 23, "parent_id": 20, "name": "Movies & TV", "slug": "movies-tv", 
     "description": "DVDs, Blu-rays, and digital media", "image_url": None, 
     "is_active": True, "sort_order": 3},
    
    # Beauty & Health (Parent Category)
    {"id": 24, "parent_id": None, "name": "Beauty & Health", "slug": "beauty-health", 
     "description": "Beauty products and health items", "image_url": None, 
     "is_active": True, "sort_order": 6},
    
    # Beauty & Health Subcategories
    {"id": 25, "parent_id": 24, "name": "Skincare", "slug": "skincare", 
     "description": "Skincare products and treatments", "image_url": None, 
     "is_active": True, "sort_order": 1},
    {"id": 26, "parent_id": 24, "name": "Makeup", "slug": "makeup", 
     "description": "Cosmetics and makeup products", "image_url": None, 
     "is_active": True, "sort_order": 2},
    {"id": 27, "parent_id": 24, "name": "Health Supplements", "slug": "health-supplements", 
     "description": "Vitamins and health supplements", "image_url": None, 
     "is_active": True, "sort_order": 3},
    
    # Toys & Games (Parent Category)
    {"id": 28, "parent_id": None, "name": "Toys & Games", "slug": "toys-games", 
     "description": "Toys and games for all ages", "image_url": None, 
     "is_active": True, "sort_order": 7},
    
    # Toys & Games Subcategories
    {"id": 29, "parent_id": 28, "name": "Action Figures", "slug": "action-figures", 
     "description": "Action figures and collectibles", "image_url": None, 
     "is_active": True, "sort_order": 1},
    {"id": 30, "parent_id": 28, "name": "Board Games", "slug": "board-games", 
     "description": "Board games and puzzles", "image_url": None, 
     "is_active": True, "sort_order": 2},
]


def create_excel():
    wb = Workbook()
    ws = wb.active
    ws.title = "Categories"
    
    # Headers matching the Category model
    headers = ["id", "parent_id", "name", "slug", "description", "image_url", "is_active", "sort_order"]
    
    # Add headers
    for col, header in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=header)
    
    # Add data
    for row_idx, category in enumerate(categories, 2):
        for col_idx, header in enumerate(headers, 1):
            ws.cell(row=row_idx, column=col_idx, value=category[header])
    
    # Auto-adjust column widths
    column_widths = {
        "A": 10,   # id
        "B": 12,   # parent_id
        "C": 25,   # name
        "D": 30,   # slug
        "E": 50,   # description
        "F": 40,   # image_url
        "G": 12,   # is_active
        "H": 12,   # sort_order
    }
    
    for col_letter, width in column_widths.items():
        ws.column_dimensions[col_letter].width = width
    
    # Save the file
    output_path = "category_bulk_upload.xlsx"
    wb.save(output_path)
    print(f"Excel file created: {output_path}")
    print(f"Total categories: {len(categories)}")
    print(f"Parent categories: {sum(1 for c in categories if c['parent_id'] is None)}")
    print(f"Subcategories: {sum(1 for c in categories if c['parent_id'] is not None)}")


if __name__ == "__main__":
    create_excel()
