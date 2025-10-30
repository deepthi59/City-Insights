Show databases;
DROP DATABASE IF EXISTS city_insights;
CREATE DATABASE city_insights;
USE city_insights;
-- 1. State table
CREATE TABLE state (
  state_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL,
  code VARCHAR(10) UNIQUE
);

-- 2. City table
CREATE TABLE city (
  city_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(150) NOT NULL,
  population INT DEFAULT 0 CHECK (population >= 0),
  state_id INT NOT NULL,
  UNIQUE KEY uq_city_state (name, state_id),
  FOREIGN KEY (state_id) REFERENCES state(state_id)
    ON DELETE CASCADE
);

-- 3. Category table
CREATE TABLE category (
  category_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL,
  description VARCHAR(255)
);

-- 4. Place table
CREATE TABLE place (
  place_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  address VARCHAR(255) NOT NULL,
  description VARCHAR(255) NOT NULL,
  city_id INT NOT NULL,
  category_id INT NOT NULL,
  lat DECIMAL(9,6),
  lon DECIMAL(9,6),
  FOREIGN KEY (city_id) REFERENCES city(city_id)
    ON DELETE CASCADE,
  FOREIGN KEY (category_id) REFERENCES category(category_id)
    ON DELETE CASCADE,
  UNIQUE KEY uq_place_city (name, city_id)
);

-- 5. User table
CREATE TABLE user (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  dob DATE,
  join_date DATE DEFAULT (CURRENT_DATE)
);

-- 6. Rating table
CREATE TABLE rating (
  rating_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  place_id INT NOT NULL,
  rating_value INT CHECK (rating_value BETWEEN 1 AND 5),
  comments VARCHAR(255),
  rating_date DATE DEFAULT (CURRENT_DATE),
  FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON DELETE CASCADE,
  FOREIGN KEY (place_id) REFERENCES place(place_id)
    ON DELETE CASCADE
);
INSERT INTO state (name, code) VALUES ('Michigan', 'MI');

INSERT INTO category (name, description) VALUES
('Restaurant', 'Places serving food and beverages'),
('Cafe', 'Casual coffee and snack spots'),
('Park', 'Public recreational areas'),
('Museum', 'Cultural or historical locations'),
('Supermarket', 'Retail grocery stores');

INSERT INTO city (name, state_id) VALUES
('Detroit', 1), ('Grand Rapids', 1), ('Warren', 1),
('Ann Arbor', 1), ('Lansing', 1);
SHOW TABLES;
SELECT * FROM city;
