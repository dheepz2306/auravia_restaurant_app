"""
Run this once after configuring your MySQL database in config.py / .env:

    python seed_data.py

It will:
  1. Create all tables (if they don't already exist)
  2. Insert the default admin account
  3. Insert all 11 menu categories
  4. Insert sample menu items, gallery images and reviews

Default Admin Login:
    username: admin
    password: Admin@123
"""

from app import create_app
from models import db, Admin, Category, MenuItem, Gallery, Review

app = create_app()

CATEGORIES = [
    ("South Indian", "south-indian", "fa-bowl-rice"),
    ("North Indian", "north-indian", "fa-drumstick-bite"),
    ("Chinese", "chinese", "fa-pepper-hot"),
    ("Tandoori", "tandoori", "fa-fire"),
    ("Pizza", "pizza", "fa-pizza-slice"),
    ("Burger", "burger", "fa-burger"),
    ("Pasta", "pasta", "fa-bacon"),
    ("Seafood", "seafood", "fa-fish"),
    ("Biryani", "biryani", "fa-utensils"),
    ("Desserts", "desserts", "fa-ice-cream"),
    ("Beverages", "beverages", "fa-mug-hot"),
]

MENU_ITEMS = {
    "south-indian": [
        ("Masala Dosa", "Crisp rice crepe filled with spiced potato masala, served with chutney & sambar.", 150, "masala-dosa.jpg", True, True),
        ("Idli Sambar", "Steamed rice cakes served with lentil sambar and coconut chutney.", 110, "idli-sambar.jpg", True, False),
        ("Uttapam", "Thick savory pancake topped with onion, tomato and chilies.", 130, "uttapam.jpg", True, False),
    ],
    "north-indian": [
        ("Paneer Butter Masala", "Cottage cheese cubes in a rich, creamy tomato gravy.", 260, "paneer-butter-masala.jpg", True, True),
        ("Dal Makhani", "Slow-cooked black lentils finished with cream and butter.", 220, "dal-makhani.jpg", True, False),
        ("Butter Chicken", "Tender chicken in a velvety tomato-butter gravy.", 320, "butter-chicken.jpg", False, True),
    ],
    "chinese": [
        ("Veg Manchurian", "Crispy vegetable balls tossed in tangy Indo-Chinese sauce.", 210, "veg-manchurian.jpg", True, False),
        ("Chicken Fried Rice", "Wok-tossed rice with chicken, egg and spring onion.", 250, "chicken-fried-rice.jpg", False, False),
        ("Chilli Paneer", "Paneer tossed in a spicy soy-chilli glaze.", 230, "chilli-paneer.jpg", True, False),
    ],
    "tandoori": [
        ("Tandoori Chicken (Half)", "Char-grilled chicken marinated in yogurt & tandoori spices.", 340, "tandoori-chicken.jpg", False, True),
        ("Paneer Tikka", "Smoky grilled paneer cubes with bell peppers and onion.", 260, "paneer-tikka.jpg", True, False),
        ("Seekh Kebab", "Minced meat skewers grilled over charcoal.", 300, "seekh-kebab.jpg", False, False),
    ],
    "pizza": [
        ("Margherita Pizza", "Classic pizza with tomato, mozzarella and fresh basil.", 280, "margherita-pizza.jpg", True, False),
        ("Chicken Tikka Pizza", "Loaded with spiced chicken tikka and onions.", 380, "chicken-tikka-pizza.jpg", False, True),
    ],
    "burger": [
        ("Classic Veg Burger", "Crispy veg patty with lettuce, cheese and house sauce.", 170, "veg-burger.jpg", True, False),
        ("Grilled Chicken Burger", "Juicy grilled chicken breast with smoky mayo.", 220, "chicken-burger.jpg", False, False),
    ],
    "pasta": [
        ("Penne Alfredo", "Penne pasta in a creamy parmesan alfredo sauce.", 260, "penne-alfredo.jpg", True, False),
        ("Spaghetti Arrabbiata", "Spaghetti tossed in a fiery tomato-garlic sauce.", 250, "spaghetti-arrabbiata.jpg", True, False),
    ],
    "seafood": [
        ("Grilled Fish", "Fresh catch of the day grilled with lemon-herb butter.", 420, "grilled-fish.jpg", False, True),
        ("Prawn Masala", "Prawns simmered in a spiced coconut-tomato masala.", 400, "prawn-masala.jpg", False, False),
    ],
    "biryani": [
        ("Hyderabadi Chicken Biryani", "Fragrant basmati rice layered with marinated chicken.", 320, "chicken-biryani.jpg", False, True),
        ("Veg Dum Biryani", "Aromatic basmati rice dum-cooked with mixed vegetables.", 260, "veg-biryani.jpg", True, False),
    ],
    "desserts": [
        ("Gulab Jamun", "Warm milk-solid dumplings soaked in rose-cardamom syrup.", 90, "gulab-jamun.jpg", True, False),
        ("Chocolate Lava Cake", "Molten chocolate cake served with vanilla ice cream.", 160, "lava-cake.jpg", True, True),
    ],
    "beverages": [
        ("Masala Chai", "Traditional spiced Indian tea.", 60, "masala-chai.jpg", True, False),
        ("Fresh Lime Soda", "Refreshing lime soda, sweet or salted.", 80, "lime-soda.jpg", True, False),
    ],
}

GALLERY = [
    ("Elegant Dining Hall", "ambience-1.jpg", "Ambience"),
    ("Private Dining Suite", "ambience-2.jpg", "Ambience"),
    ("Signature Platter", "food-1.jpg", "Food"),
    ("Live Grill Station", "food-2.jpg", "Food"),
]

REVIEWS = [
    ("Ananya Krishnan", 5, "The ambience is stunning and the butter chicken was easily the best I have had in years."),
    ("Rahul Mehta", 5, "AURAVIA never disappoints. Impeccable service and the biryani is out of this world."),
    ("Priya Iyer", 4, "Loved the tandoori platter. A perfect spot for anniversary dinners."),
]


def run():
    with app.app_context():
        db.create_all()

        # ---- Admin ----
        if not Admin.query.filter_by(username="admin").first():
            admin = Admin(name="Restaurant Admin", username="admin", email="admin@auravia.com")
            admin.set_password("Admin@123")
            db.session.add(admin)
            print("✔ Default admin created (username: admin / password: Admin@123)")

        # ---- Categories ----
        slug_to_cat = {}
        for name, slug, icon in CATEGORIES:
            cat = Category.query.filter_by(slug=slug).first()
            if not cat:
                cat = Category(name=name, slug=slug, icon=icon, display_order=len(slug_to_cat))
                db.session.add(cat)
                db.session.flush()
            slug_to_cat[slug] = cat
        print(f"✔ {len(CATEGORIES)} categories ready")

        # ---- Menu items ----
        added = 0
        for slug, items in MENU_ITEMS.items():
            cat = slug_to_cat[slug]
            for name, desc, price, image, is_veg, is_special in items:
                if not MenuItem.query.filter_by(name=name).first():
                    db.session.add(MenuItem(
                        category_id=cat.id, name=name, description=desc, price=price,
                        image=image, is_veg=is_veg, is_chef_special=is_special
                    ))
                    added += 1
        print(f"✔ {added} menu items added")

        # ---- Gallery ----
        for i, (title, image, category) in enumerate(GALLERY):
            if not Gallery.query.filter_by(image=image).first():
                db.session.add(Gallery(title=title, image=image, category=category, display_order=i))
        print(f"✔ Gallery seeded")

        # ---- Reviews ----
        for name, rating, message in REVIEWS:
            if not Review.query.filter_by(customer_name=name).first():
                db.session.add(Review(customer_name=name, rating=rating, message=message))
        print("✔ Reviews seeded")

        db.session.commit()
        print("\n🎉 Database seeded successfully!")


if __name__ == "__main__":
    run()
