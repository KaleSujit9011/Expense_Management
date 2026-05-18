-- Migration script to update database schema to match the backend code
-- This script adds proper category support and fixes column names

USE `expense_manager`;

-- Step 1: Create the categories table
CREATE TABLE IF NOT EXISTS `categories` (
  `category_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL UNIQUE,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Step 1a: Create the users table for login/signup
CREATE TABLE IF NOT EXISTS `users` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(255) NOT NULL UNIQUE,
  `password_hash` varchar(255) NOT NULL,
  `created_at` timestamp DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Step 2: Insert existing categories from the old data
INSERT IGNORE INTO `categories` (`name`) VALUES 
  ('Entertainment'),
  ('Shopping'),
  ('Food'),
  ('Other'),
  ('Rent');

-- Step 3: Create new expenses table with correct structure
CREATE TABLE IF NOT EXISTS `expenses_new` (
  `expense_id` int NOT NULL AUTO_INCREMENT,
  `date` date NOT NULL,
  `amount` float NOT NULL,
  `category_id` int NOT NULL,
  `description` text,
  PRIMARY KEY (`expense_id`),
  KEY `fk_category` (`category_id`),
  CONSTRAINT `fk_category` FOREIGN KEY (`category_id`) REFERENCES `categories` (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Step 4: Migrate data from old table to new table
INSERT INTO `expenses_new` (`date`, `amount`, `category_id`, `description`)
SELECT 
  `expense_date`,
  `amount`,
  COALESCE(c.`category_id`, 1) as `category_id`,
  `notes`
FROM `expenses` e
LEFT JOIN `categories` c ON e.`category` = c.`name`;

-- Step 5: Drop old table and rename new one
DROP TABLE `expenses`;
ALTER TABLE `expenses_new` RENAME TO `expenses`;

-- Verify the migration
SELECT 'Migration Complete!' as status;
SELECT COUNT(*) as total_expenses FROM expenses;
SELECT COUNT(*) as total_categories FROM categories;

-- Show sample data
SELECT e.expense_id, e.date, e.amount, c.name as category, e.description 
FROM expenses e
LEFT JOIN categories c ON e.category_id = c.category_id
LIMIT 5;
