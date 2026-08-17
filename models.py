from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import generate_password_hash, check_password_hash
from flask_login import UserMixin

db = SQLAlchemy()


# ======================================================================
#  USERS  (customers)
# ======================================================================
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    address = db.Column(db.String(255), nullable=True)
    profile_image = db.Column(db.String(255), default="default-avatar.png")
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    cart_items = db.relationship("Cart", backref="user", cascade="all, delete-orphan", lazy=True)
    orders = db.relationship("Order", backref="user", cascade="all, delete-orphan", lazy=True)
    reservations = db.relationship("Reservation", backref="user", cascade="all, delete-orphan", lazy=True)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password).decode("utf-8")

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def get_id(self):
        return f"user-{self.id}"


# ======================================================================
#  ADMINS
# ======================================================================
class Admin(UserMixin, db.Model):
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password).decode("utf-8")

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def get_id(self):
        return f"admin-{self.id}"


# ======================================================================
#  CATEGORIES
# ======================================================================
class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(80), unique=True, nullable=False)
    icon = db.Column(db.String(50), default="fa-utensils")
    display_order = db.Column(db.Integer, default=0)

    menu_items = db.relationship("MenuItem", backref="category", cascade="all, delete-orphan", lazy=True)


# ======================================================================
#  MENU ITEMS
# ======================================================================
class MenuItem(db.Model):
    __tablename__ = "menu_items"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(400))
    price = db.Column(db.Numeric(8, 2), nullable=False)
    image = db.Column(db.String(255), default="menu-placeholder.jpg")
    is_veg = db.Column(db.Boolean, default=True)
    is_chef_special = db.Column(db.Boolean, default=False)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price": float(self.price),
            "image": self.image,
            "is_veg": self.is_veg,
        }


# ======================================================================
#  CART
# ======================================================================
class Cart(db.Model):
    __tablename__ = "cart"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_items.id"), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    menu_item = db.relationship("MenuItem")

    @property
    def subtotal(self):
        return float(self.menu_item.price) * self.quantity


# ======================================================================
#  ORDERS
# ======================================================================
class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    order_number = db.Column(db.String(30), unique=True, nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    order_type = db.Column(db.String(20), default="Delivery")  # Delivery / Pickup
    delivery_address = db.Column(db.String(255))
    payment_method = db.Column(db.String(30), default="Cash on Delivery")
    status = db.Column(db.String(30), default="Pending")  # Pending/Confirmed/Preparing/Out for Delivery/Delivered/Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship("OrderItem", backref="order", cascade="all, delete-orphan", lazy=True)


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_items.id"), nullable=False)
    item_name = db.Column(db.String(150), nullable=False)  # snapshot at order time
    price = db.Column(db.Numeric(8, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

    menu_item = db.relationship("MenuItem")

    @property
    def subtotal(self):
        return float(self.price) * self.quantity


# ======================================================================
#  RESERVATIONS
# ======================================================================
class Reservation(db.Model):
    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    reservation_date = db.Column(db.Date, nullable=False)
    reservation_time = db.Column(db.String(20), nullable=False)
    guests = db.Column(db.Integer, nullable=False)
    special_request = db.Column(db.String(400))
    status = db.Column(db.String(30), default="Pending")  # Pending/Confirmed/Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ======================================================================
#  CONTACT MESSAGES
# ======================================================================
class Contact(db.Model):
    __tablename__ = "contacts"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(20))
    subject = db.Column(db.String(200))
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ======================================================================
#  GALLERY
# ======================================================================
class Gallery(db.Model):
    __tablename__ = "gallery"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150))
    image = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(50), default="Ambience")  # Ambience/Food/Events
    display_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ======================================================================
#  REVIEWS (customer testimonials shown on homepage)
# ======================================================================
class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    customer_name = db.Column(db.String(120), nullable=False)
    rating = db.Column(db.Integer, default=5)  # 1-5
    message = db.Column(db.String(500), nullable=False)
    is_approved = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
