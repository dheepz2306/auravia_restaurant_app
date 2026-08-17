-- =====================================================================
--  AURAVIA — Full MySQL Schema + Sample Data
--  Run this manually if you prefer NOT to use the auto-create /
--  seed_data.py path. Compatible with MySQL 8.x / MariaDB 10.5+
-- =====================================================================

CREATE DATABASE IF NOT EXISTS auravia_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE auravia_db;

-- ---------------------------------------------------------------------
-- USERS (customers)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  phone VARCHAR(20),
  password_hash VARCHAR(255) NOT NULL,
  address VARCHAR(255),
  profile_image VARCHAR(255) DEFAULT 'default-avatar.png',
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- ADMINS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS admins (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  username VARCHAR(80) NOT NULL UNIQUE,
  email VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- CATEGORIES
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(80) NOT NULL UNIQUE,
  slug VARCHAR(80) NOT NULL UNIQUE,
  icon VARCHAR(50) DEFAULT 'fa-utensils',
  display_order INT DEFAULT 0
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- MENU ITEMS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS menu_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  category_id INT NOT NULL,
  name VARCHAR(150) NOT NULL,
  description VARCHAR(400),
  price DECIMAL(8,2) NOT NULL,
  image VARCHAR(255) DEFAULT 'menu-placeholder.jpg',
  is_veg TINYINT(1) DEFAULT 1,
  is_chef_special TINYINT(1) DEFAULT 0,
  is_available TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- CART
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS cart (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  menu_item_id INT NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  added_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (menu_item_id) REFERENCES menu_items(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- ORDERS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  order_number VARCHAR(30) NOT NULL UNIQUE,
  total_amount DECIMAL(10,2) NOT NULL,
  order_type VARCHAR(20) DEFAULT 'Delivery',
  delivery_address VARCHAR(255),
  payment_method VARCHAR(30) DEFAULT 'Cash on Delivery',
  status VARCHAR(30) DEFAULT 'Pending',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- ORDER ITEMS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL,
  menu_item_id INT NOT NULL,
  item_name VARCHAR(150) NOT NULL,
  price DECIMAL(8,2) NOT NULL,
  quantity INT NOT NULL,
  FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
  FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- RESERVATIONS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS reservations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  name VARCHAR(120) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  email VARCHAR(150) NOT NULL,
  reservation_date DATE NOT NULL,
  reservation_time VARCHAR(20) NOT NULL,
  guests INT NOT NULL,
  special_request VARCHAR(400),
  status VARCHAR(30) DEFAULT 'Pending',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- CONTACTS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS contacts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(150) NOT NULL,
  phone VARCHAR(20),
  subject VARCHAR(200),
  message TEXT NOT NULL,
  is_read TINYINT(1) DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- GALLERY
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS gallery (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(150),
  image VARCHAR(255) NOT NULL,
  category VARCHAR(50) DEFAULT 'Ambience',
  display_order INT DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- REVIEWS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS reviews (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  customer_name VARCHAR(120) NOT NULL,
  rating INT DEFAULT 5,
  message VARCHAR(500) NOT NULL,
  is_approved TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;


-- =====================================================================
--  SAMPLE DATA
-- =====================================================================

-- Default Admin  ->  username: admin   password: Admin@123
-- (hash below generated with Flask-Bcrypt; app.py/seed_data.py will
--  regenerate a fresh one automatically the first time you run it)
INSERT INTO admins (name, username, email, password_hash) VALUES
('Restaurant Admin', 'admin', 'admin@auravia.com',
 '$2b$12$KIXQ8sB1r6z9m3w1H0nQqOe1i8G4Xo1p0O8w6M9Xr1eQzT8y0kS8O');

-- Categories
INSERT INTO categories (name, slug, icon, display_order) VALUES
('South Indian', 'south-indian', 'fa-bowl-rice', 1),
('North Indian', 'north-indian', 'fa-drumstick-bite', 2),
('Chinese', 'chinese', 'fa-pepper-hot', 3),
('Tandoori', 'tandoori', 'fa-fire', 4),
('Pizza', 'pizza', 'fa-pizza-slice', 5),
('Burger', 'burger', 'fa-burger', 6),
('Pasta', 'pasta', 'fa-bacon', 7),
('Seafood', 'seafood', 'fa-fish', 8),
('Biryani', 'biryani', 'fa-utensils', 9),
('Desserts', 'desserts', 'fa-ice-cream', 10),
('Beverages', 'beverages', 'fa-mug-hot', 11);

-- Menu items (sample; ~2-3 per category)
INSERT INTO menu_items (category_id, name, description, price, image, is_veg, is_chef_special) VALUES
(1, 'Masala Dosa', 'Crisp rice crepe filled with spiced potato masala, served with chutney & sambar.', 150, 'masala-dosa.jpg', 1, 1),
(1, 'Idli Sambar', 'Steamed rice cakes served with lentil sambar and coconut chutney.', 110, 'idli-sambar.jpg', 1, 0),
(1, 'Uttapam', 'Thick savory pancake topped with onion, tomato and chilies.', 130, 'uttapam.jpg', 1, 0),

(2, 'Paneer Butter Masala', 'Cottage cheese cubes in a rich, creamy tomato gravy.', 260, 'paneer-butter-masala.jpg', 1, 1),
(2, 'Dal Makhani', 'Slow-cooked black lentils finished with cream and butter.', 220, 'dal-makhani.jpg', 1, 0),
(2, 'Butter Chicken', 'Tender chicken in a velvety tomato-butter gravy.', 320, 'butter-chicken.jpg', 0, 1),

(3, 'Veg Manchurian', 'Crispy vegetable balls tossed in tangy Indo-Chinese sauce.', 210, 'veg-manchurian.jpg', 1, 0),
(3, 'Chicken Fried Rice', 'Wok-tossed rice with chicken, egg and spring onion.', 250, 'chicken-fried-rice.jpg', 0, 0),
(3, 'Chilli Paneer', 'Paneer tossed in a spicy soy-chilli glaze.', 230, 'chilli-paneer.jpg', 1, 0),

(4, 'Tandoori Chicken (Half)', 'Char-grilled chicken marinated in yogurt & tandoori spices.', 340, 'tandoori-chicken.jpg', 0, 1),
(4, 'Paneer Tikka', 'Smoky grilled paneer cubes with bell peppers and onion.', 260, 'paneer-tikka.jpg', 1, 0),
(4, 'Seekh Kebab', 'Minced meat skewers grilled over charcoal.', 300, 'seekh-kebab.jpg', 0, 0),

(5, 'Margherita Pizza', 'Classic pizza with tomato, mozzarella and fresh basil.', 280, 'margherita-pizza.jpg', 1, 0),
(5, 'Chicken Tikka Pizza', 'Loaded with spiced chicken tikka and onions.', 380, 'chicken-tikka-pizza.jpg', 0, 1),

(6, 'Classic Veg Burger', 'Crispy veg patty with lettuce, cheese and house sauce.', 170, 'veg-burger.jpg', 1, 0),
(6, 'Grilled Chicken Burger', 'Juicy grilled chicken breast with smoky mayo.', 220, 'chicken-burger.jpg', 0, 0),

(7, 'Penne Alfredo', 'Penne pasta in a creamy parmesan alfredo sauce.', 260, 'penne-alfredo.jpg', 1, 0),
(7, 'Spaghetti Arrabbiata', 'Spaghetti tossed in a fiery tomato-garlic sauce.', 250, 'spaghetti-arrabbiata.jpg', 1, 0),

(8, 'Grilled Fish', 'Fresh catch of the day grilled with lemon-herb butter.', 420, 'grilled-fish.jpg', 0, 1),
(8, 'Prawn Masala', 'Prawns simmered in a spiced coconut-tomato masala.', 400, 'prawn-masala.jpg', 0, 0),

(9, 'Hyderabadi Chicken Biryani', 'Fragrant basmati rice layered with marinated chicken.', 320, 'chicken-biryani.jpg', 0, 1),
(9, 'Veg Dum Biryani', 'Aromatic basmati rice dum-cooked with mixed vegetables.', 260, 'veg-biryani.jpg', 1, 0),

(10, 'Gulab Jamun', 'Warm milk-solid dumplings soaked in rose-cardamom syrup.', 90, 'gulab-jamun.jpg', 1, 0),
(10, 'Chocolate Lava Cake', 'Molten chocolate cake served with vanilla ice cream.', 160, 'lava-cake.jpg', 1, 1),

(11, 'Masala Chai', 'Traditional spiced Indian tea.', 60, 'masala-chai.jpg', 1, 0),
(11, 'Fresh Lime Soda', 'Refreshing lime soda, sweet or salted.', 80, 'lime-soda.jpg', 1, 0);

-- Sample reviews
INSERT INTO reviews (customer_name, rating, message) VALUES
('Ananya Krishnan', 5, 'The ambience is stunning and the butter chicken was easily the best I have had in years.'),
('Rahul Mehta', 5, 'AURAVIA never disappoints. Impeccable service and the biryani is out of this world.'),
('Priya Iyer', 4, 'Loved the tandoori platter. A perfect spot for anniversary dinners.');

-- Sample gallery entries
INSERT INTO gallery (title, image, category, display_order) VALUES
('Elegant Dining Hall', 'ambience-1.jpg', 'Ambience', 1),
('Private Dining Suite', 'ambience-2.jpg', 'Ambience', 2),
('Signature Platter', 'food-1.jpg', 'Food', 3),
('Live Grill Station', 'food-2.jpg', 'Food', 4);
