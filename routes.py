import uuid
import secrets
from functools import wraps
from datetime import datetime

from flask import (
    render_template, request, redirect, url_for, flash, jsonify, session, abort
)
from flask_login import (
    login_user, logout_user, login_required, current_user
)
from sqlalchemy import func

from models import (
    db, User, Admin, Category, MenuItem, Cart, Order, OrderItem,
    Reservation, Contact, Gallery, Review
)


# ----------------------------------------------------------------------
# Access-control decorators
# ----------------------------------------------------------------------
def customer_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not isinstance(current_user, User):
            flash("Please log in to your account to continue.", "warning")
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not isinstance(current_user, Admin):
            flash("Admin login required.", "warning")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper


def register_routes(app):

    # ==================================================================
    #  PUBLIC PAGES
    # ==================================================================
    @app.route("/")
    def home():
        import random
        pool = MenuItem.query.filter_by(is_available=True).all()
        featured = random.sample(pool, min(6, len(pool))) if pool else []
        specials = MenuItem.query.filter_by(is_chef_special=True, is_available=True).limit(4).all()
        reviews = Review.query.filter_by(is_approved=True).order_by(Review.created_at.desc()).limit(6).all()
        gallery_preview = Gallery.query.order_by(Gallery.display_order).limit(8).all()
        return render_template(
            "index.html", featured=featured, specials=specials,
            reviews=reviews, gallery_preview=gallery_preview
        )

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/menu")
    def menu():
        categories = Category.query.order_by(Category.display_order).all()
        active_slug = request.args.get("category")
        search = request.args.get("q", "").strip()

        query = MenuItem.query.filter_by(is_available=True)
        if active_slug:
            cat = Category.query.filter_by(slug=active_slug).first()
            if cat:
                query = query.filter_by(category_id=cat.id)
        if search:
            query = query.filter(MenuItem.name.ilike(f"%{search}%"))
        items = query.order_by(MenuItem.category_id, MenuItem.name).all()

        return render_template(
            "menu.html", categories=categories, items=items,
            active_slug=active_slug, search=search
        )

    @app.route("/gallery")
    def gallery():
        images = Gallery.query.order_by(Gallery.display_order.desc()).all()
        return render_template("gallery.html", images=images)

    @app.route("/reservation", methods=["GET", "POST"])
    def reservation():
        if request.method == "POST":
            try:
                res = Reservation(
                    user_id=current_user.id if current_user.is_authenticated and isinstance(current_user, User) else None,
                    name=request.form["name"].strip(),
                    phone=request.form["phone"].strip(),
                    email=request.form["email"].strip(),
                    reservation_date=datetime.strptime(request.form["date"], "%Y-%m-%d").date(),
                    reservation_time=request.form["time"],
                    guests=int(request.form["guests"]),
                    special_request=request.form.get("special_request", "").strip(),
                )
                db.session.add(res)
                db.session.commit()
                flash("Your table has been requested! We will confirm shortly by phone/email.", "success")
                return redirect(url_for("reservation"))
            except Exception as exc:
                db.session.rollback()
                flash(f"Could not process reservation. Please check your details. ({exc})", "danger")
        return render_template("reservation.html")

    @app.route("/contact", methods=["GET", "POST"])
    def contact():
        if request.method == "POST":
            msg = Contact(
                name=request.form["name"].strip(),
                email=request.form["email"].strip(),
                phone=request.form.get("phone", "").strip(),
                subject=request.form.get("subject", "General Inquiry").strip(),
                message=request.form["message"].strip(),
            )
            db.session.add(msg)
            db.session.commit()
            flash("Thank you! Your message has been sent. We'll get back to you soon.", "success")
            return redirect(url_for("contact"))
        return render_template("contact.html")

    # ==================================================================
    #  CUSTOMER AUTH
    # ==================================================================
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated and isinstance(current_user, User):
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            full_name = request.form["full_name"].strip()
            email = request.form["email"].strip().lower()
            phone = request.form.get("phone", "").strip()
            password = request.form["password"]
            confirm = request.form["confirm_password"]

            if password != confirm:
                flash("Passwords do not match.", "danger")
                return redirect(url_for("register"))
            if User.query.filter_by(email=email).first():
                flash("An account with this email already exists.", "danger")
                return redirect(url_for("register"))

            user = User(full_name=full_name, email=email, phone=phone)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Account created successfully! Please log in.", "success")
            return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated and isinstance(current_user, User):
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            email = request.form["email"].strip().lower()
            password = request.form["password"]
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(password):
                login_user(user, remember=True)
                flash(f"Welcome back, {user.full_name.split()[0]}!", "success")
                nxt = request.args.get("next")
                return redirect(nxt or url_for("dashboard"))
            flash("Invalid email or password.", "danger")
        return render_template("login.html")

    @app.route("/forgot-password", methods=["GET", "POST"])
    def forgot_password():
        if request.method == "POST":
            email = request.form["email"].strip().lower()
            new_password = request.form["new_password"]
            confirm = request.form["confirm_password"]
            user = User.query.filter_by(email=email).first()

            if not user:
                flash("No account found with that email.", "danger")
            elif new_password != confirm:
                flash("Passwords do not match.", "danger")
            else:
                user.set_password(new_password)
                db.session.commit()
                flash("Password reset successfully. Please log in.", "success")
                return redirect(url_for("login"))
        return render_template("forgot_password.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "info")
        return redirect(url_for("home"))

    # ==================================================================
    #  CUSTOMER DASHBOARD AREA
    # ==================================================================
    @app.route("/dashboard")
    @customer_required
    def dashboard():
        order_count = Order.query.filter_by(user_id=current_user.id).count()
        reservation_count = Reservation.query.filter_by(user_id=current_user.id).count()
        recent_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).limit(5).all()
        upcoming_reservations = (
            Reservation.query.filter_by(user_id=current_user.id)
            .filter(Reservation.reservation_date >= datetime.utcnow().date())
            .order_by(Reservation.reservation_date).limit(5).all()
        )
        return render_template(
            "customer/dashboard.html", order_count=order_count,
            reservation_count=reservation_count, recent_orders=recent_orders,
            upcoming_reservations=upcoming_reservations
        )

    @app.route("/profile", methods=["GET", "POST"])
    @customer_required
    def profile():
        if request.method == "POST":
            current_user.full_name = request.form["full_name"].strip()
            current_user.phone = request.form.get("phone", "").strip()
            current_user.address = request.form.get("address", "").strip()
            new_password = request.form.get("new_password", "").strip()
            if new_password:
                current_user.set_password(new_password)
            db.session.commit()
            flash("Profile updated successfully.", "success")
            return redirect(url_for("profile"))
        return render_template("customer/profile.html")

    # ---- Cart ---------------------------------------------------------
    @app.route("/cart")
    @customer_required
    def cart():
        items = Cart.query.filter_by(user_id=current_user.id).all()
        total = sum(i.subtotal for i in items)
        return render_template("customer/cart.html", items=items, total=total)

    @app.route("/cart/add", methods=["POST"])
    @customer_required
    def cart_add():
        menu_item_id = int(request.form["menu_item_id"])
        qty = int(request.form.get("quantity", 1))
        existing = Cart.query.filter_by(user_id=current_user.id, menu_item_id=menu_item_id).first()
        if existing:
            existing.quantity += qty
        else:
            db.session.add(Cart(user_id=current_user.id, menu_item_id=menu_item_id, quantity=qty))
        db.session.commit()
        cart_count = sum(c.quantity for c in Cart.query.filter_by(user_id=current_user.id).all())
        if request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({"success": True, "cart_count": cart_count})
        flash("Item added to cart.", "success")
        return redirect(url_for("menu"))

    @app.route("/cart/update/<int:cart_id>", methods=["POST"])
    @customer_required
    def cart_update(cart_id):
        item = Cart.query.filter_by(id=cart_id, user_id=current_user.id).first_or_404()
        qty = int(request.form.get("quantity", 1))
        if qty <= 0:
            db.session.delete(item)
        else:
            item.quantity = qty
        db.session.commit()
        return redirect(url_for("cart"))

    @app.route("/cart/remove/<int:cart_id>", methods=["POST"])
    @customer_required
    def cart_remove(cart_id):
        item = Cart.query.filter_by(id=cart_id, user_id=current_user.id).first_or_404()
        db.session.delete(item)
        db.session.commit()
        flash("Item removed from cart.", "info")
        return redirect(url_for("cart"))

    # ---- Checkout / Orders --------------------------------------------
    @app.route("/checkout", methods=["GET", "POST"])
    @customer_required
    def checkout():
        items = Cart.query.filter_by(user_id=current_user.id).all()
        if not items:
            flash("Your cart is empty.", "warning")
            return redirect(url_for("menu"))
        total = sum(i.subtotal for i in items)

        if request.method == "POST":
            order = Order(
                user_id=current_user.id,
                order_number="WH" + uuid.uuid4().hex[:8].upper(),
                total_amount=total,
                order_type=request.form.get("order_type", "Delivery"),
                delivery_address=request.form.get("address", current_user.address or ""),
                payment_method=request.form.get("payment_method", "Cash on Delivery"),
                status="Pending",
            )
            db.session.add(order)
            db.session.flush()  # get order.id before commit

            for c in items:
                db.session.add(OrderItem(
                    order_id=order.id,
                    menu_item_id=c.menu_item_id,
                    item_name=c.menu_item.name,
                    price=c.menu_item.price,
                    quantity=c.quantity,
                ))
                db.session.delete(c)

            db.session.commit()
            flash(f"Order placed successfully! Your order number is {order.order_number}.", "success")
            return redirect(url_for("order_history"))

        return render_template("customer/checkout.html", items=items, total=total)

    @app.route("/orders")
    @customer_required
    def order_history():
        orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
        return render_template("customer/order_history.html", orders=orders)

    @app.route("/reservations/history")
    @customer_required
    def reservation_history():
        reservations = Reservation.query.filter_by(user_id=current_user.id).order_by(Reservation.reservation_date.desc()).all()
        return render_template("customer/reservation_history.html", reservations=reservations)

    # ==================================================================
    #  ADMIN AUTH
    # ==================================================================
    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if current_user.is_authenticated and isinstance(current_user, Admin):
            return redirect(url_for("admin_dashboard"))
        if request.method == "POST":
            username = request.form["username"].strip()
            password = request.form["password"]
            admin = Admin.query.filter_by(username=username).first()
            if admin and admin.check_password(password):
                login_user(admin, remember=True)
                return redirect(url_for("admin_dashboard"))
            flash("Invalid admin credentials.", "danger")
        return render_template("admin/login.html")

    @app.route("/admin/logout")
    @admin_required
    def admin_logout():
        logout_user()
        return redirect(url_for("admin_login"))

    # ==================================================================
    #  ADMIN DASHBOARD
    # ==================================================================
    @app.route("/admin")
    @app.route("/admin/dashboard")
    @admin_required
    def admin_dashboard():
        total_customers = User.query.count()
        total_orders = Order.query.count()
        total_revenue = db.session.query(func.coalesce(func.sum(Order.total_amount), 0)).scalar()
        total_reservations = Reservation.query.count()
        pending_reservations = Reservation.query.filter_by(status="Pending").count()
        unread_messages = Contact.query.filter_by(is_read=False).count()
        recent_orders = Order.query.order_by(Order.created_at.desc()).limit(6).all()
        recent_reservations = Reservation.query.order_by(Reservation.created_at.desc()).limit(6).all()

        return render_template(
            "admin/dashboard.html",
            total_customers=total_customers, total_orders=total_orders,
            total_revenue=total_revenue, total_reservations=total_reservations,
            pending_reservations=pending_reservations, unread_messages=unread_messages,
            recent_orders=recent_orders, recent_reservations=recent_reservations,
        )

    # ---- Manage Categories --------------------------------------------
    @app.route("/admin/categories", methods=["GET", "POST"])
    @admin_required
    def admin_categories():
        if request.method == "POST":
            name = request.form["name"].strip()
            slug = name.lower().replace(" ", "-")
            icon = request.form.get("icon", "fa-utensils").strip()
            if Category.query.filter_by(slug=slug).first():
                flash("Category already exists.", "warning")
            else:
                db.session.add(Category(name=name, slug=slug, icon=icon,
                                         display_order=Category.query.count()))
                db.session.commit()
                flash("Category added.", "success")
            return redirect(url_for("admin_categories"))
        categories = Category.query.order_by(Category.display_order).all()
        return render_template("admin/categories.html", categories=categories)

    @app.route("/admin/categories/delete/<int:cat_id>", methods=["POST"])
    @admin_required
    def admin_category_delete(cat_id):
        cat = Category.query.get_or_404(cat_id)
        db.session.delete(cat)
        db.session.commit()
        flash("Category deleted.", "info")
        return redirect(url_for("admin_categories"))

    # ---- Manage Menu Items ---------------------------------------------
    @app.route("/admin/menu-items", methods=["GET", "POST"])
    @admin_required
    def admin_menu_items():
        if request.method == "POST":
            item = MenuItem(
                category_id=int(request.form["category_id"]),
                name=request.form["name"].strip(),
                description=request.form.get("description", "").strip(),
                price=float(request.form["price"]),
                image=request.form.get("image", "").strip() or "menu-placeholder.jpg",
                is_veg=(request.form.get("is_veg") == "veg"),
                is_chef_special=bool(request.form.get("is_chef_special")),
            )
            db.session.add(item)
            db.session.commit()
            flash("Menu item added.", "success")
            return redirect(url_for("admin_menu_items"))
        items = MenuItem.query.order_by(MenuItem.category_id).all()
        categories = Category.query.order_by(Category.display_order).all()
        return render_template("admin/menu_items.html", items=items, categories=categories)

    @app.route("/admin/menu-items/edit/<int:item_id>", methods=["POST"])
    @admin_required
    def admin_menu_item_edit(item_id):
        item = MenuItem.query.get_or_404(item_id)
        item.category_id = int(request.form["category_id"])
        item.name = request.form["name"].strip()
        item.description = request.form.get("description", "").strip()
        item.price = float(request.form["price"])
        item.image = request.form.get("image", "").strip() or item.image
        item.is_veg = (request.form.get("is_veg") == "veg")
        item.is_chef_special = bool(request.form.get("is_chef_special"))
        item.is_available = bool(request.form.get("is_available"))
        db.session.commit()
        flash("Menu item updated.", "success")
        return redirect(url_for("admin_menu_items"))

    @app.route("/admin/menu-items/delete/<int:item_id>", methods=["POST"])
    @admin_required
    def admin_menu_item_delete(item_id):
        item = MenuItem.query.get_or_404(item_id)
        db.session.delete(item)
        db.session.commit()
        flash("Menu item deleted.", "info")
        return redirect(url_for("admin_menu_items"))

    # ---- Manage Orders --------------------------------------------------
    @app.route("/admin/orders")
    @admin_required
    def admin_orders():
        orders = Order.query.order_by(Order.created_at.desc()).all()
        return render_template("admin/orders.html", orders=orders)

    @app.route("/admin/orders/status/<int:order_id>", methods=["POST"])
    @admin_required
    def admin_order_status(order_id):
        order = Order.query.get_or_404(order_id)
        order.status = request.form["status"]
        db.session.commit()
        flash("Order status updated.", "success")
        return redirect(url_for("admin_orders"))

    # ---- Manage Reservations ---------------------------------------------
    @app.route("/admin/reservations")
    @admin_required
    def admin_reservations():
        reservations = Reservation.query.order_by(Reservation.reservation_date.desc()).all()
        return render_template("admin/reservations.html", reservations=reservations)

    @app.route("/admin/reservations/status/<int:res_id>", methods=["POST"])
    @admin_required
    def admin_reservation_status(res_id):
        res = Reservation.query.get_or_404(res_id)
        res.status = request.form["status"]
        db.session.commit()
        flash("Reservation status updated.", "success")
        return redirect(url_for("admin_reservations"))

    # ---- Manage Customers -------------------------------------------------
    @app.route("/admin/customers")
    @admin_required
    def admin_customers():
        customers = User.query.order_by(User.created_at.desc()).all()
        return render_template("admin/customers.html", customers=customers)

    @app.route("/admin/customers/toggle/<int:user_id>", methods=["POST"])
    @admin_required
    def admin_customer_toggle(user_id):
        user = User.query.get_or_404(user_id)
        user.is_active = not user.is_active
        db.session.commit()
        flash("Customer status updated.", "success")
        return redirect(url_for("admin_customers"))

    # ---- Manage Gallery ------------------------------------------------
    @app.route("/admin/gallery", methods=["GET", "POST"])
    @admin_required
    def admin_gallery():
        if request.method == "POST":
            img = Gallery(
                title=request.form.get("title", "").strip(),
                image=request.form["image"].strip(),
                category=request.form.get("category", "Ambience"),
                display_order=Gallery.query.count(),
            )
            db.session.add(img)
            db.session.commit()
            flash("Gallery image added.", "success")
            return redirect(url_for("admin_gallery"))
        images = Gallery.query.order_by(Gallery.display_order.desc()).all()
        return render_template("admin/gallery.html", images=images)

    @app.route("/admin/gallery/delete/<int:img_id>", methods=["POST"])
    @admin_required
    def admin_gallery_delete(img_id):
        img = Gallery.query.get_or_404(img_id)
        db.session.delete(img)
        db.session.commit()
        flash("Image removed.", "info")
        return redirect(url_for("admin_gallery"))

    # ---- Contact Messages ------------------------------------------------
    @app.route("/admin/messages")
    @admin_required
    def admin_messages():
        messages = Contact.query.order_by(Contact.created_at.desc()).all()
        return render_template("admin/messages.html", messages=messages)

    @app.route("/admin/messages/read/<int:msg_id>", methods=["POST"])
    @admin_required
    def admin_message_read(msg_id):
        msg = Contact.query.get_or_404(msg_id)
        msg.is_read = True
        db.session.commit()
        return redirect(url_for("admin_messages"))

    @app.route("/admin/messages/delete/<int:msg_id>", methods=["POST"])
    @admin_required
    def admin_message_delete(msg_id):
        msg = Contact.query.get_or_404(msg_id)
        db.session.delete(msg)
        db.session.commit()
        return redirect(url_for("admin_messages"))

    # ==================================================================
    #  ERROR HANDLERS
    # ==================================================================
    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("500.html"), 500
