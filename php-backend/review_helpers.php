<?php
// review_helpers.php - Shared schema and formatting helpers for food reviews

/**
 * Ensure menu_items has rating and review_count columns.
 */
function ensureFoodReviewsMenuColumns(PDO $pdo): void {
    $colRating = $pdo->query("SHOW COLUMNS FROM menu_items LIKE 'rating'")->fetch();
    if (!$colRating) {
        $pdo->exec("ALTER TABLE menu_items ADD COLUMN rating DECIMAL(3,2) NULL DEFAULT NULL");
    }

    $colCount = $pdo->query("SHOW COLUMNS FROM menu_items LIKE 'review_count'")->fetch();
    if (!$colCount) {
        $pdo->exec("ALTER TABLE menu_items ADD COLUMN review_count INT NOT NULL DEFAULT 0");
    }
}

/**
 * Ensure food_reviews table and menu_items rating/review_count columns exist.
 */
function ensureFoodReviewsSchema(PDO $pdo): void {
    ensureFoodReviewsMenuColumns($pdo);

    $pdo->exec("
        CREATE TABLE IF NOT EXISTS food_reviews (
            id INT AUTO_INCREMENT PRIMARY KEY,
            menu_item_id INT NOT NULL,
            user_id INT NOT NULL,
            order_id INT NULL,
            rating TINYINT NOT NULL,
            comment TEXT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_food_reviews_menu_item FOREIGN KEY (menu_item_id) REFERENCES menu_items(id) ON DELETE CASCADE,
            CONSTRAINT fk_food_reviews_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            CONSTRAINT chk_food_reviews_rating CHECK (rating BETWEEN 1 AND 5),
            INDEX idx_food_reviews_menu_created (menu_item_id, created_at),
            UNIQUE KEY uq_food_reviews_user_item_order (user_id, menu_item_id, order_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ");
}

/**
 * Format a timestamp into compact relative time (e.g. "just now", "5m ago", "2h ago", "1d ago").
 */
function reviewFormatTimeAgo(?string $datetime): string {
    if (!$datetime || $datetime === '0000-00-00 00:00:00') {
        return 'just now';
    }
    try {
        $created = new DateTime($datetime);
        $now = new DateTime();
        $diff = max(0, $now->getTimestamp() - $created->getTimestamp());

        if ($diff < 60) {
            return 'just now';
        }
        if ($diff < 3600) {
            return floor($diff / 60) . 'm ago';
        }
        if ($diff < 86400) {
            return floor($diff / 3600) . 'h ago';
        }
        if ($diff < 2592000) {
            return floor($diff / 86400) . 'd ago';
        }
        if ($diff < 31536000) {
            return floor($diff / 2592000) . 'mo ago';
        }
        return floor($diff / 31536000) . 'y ago';
    } catch (Exception $e) {
        return 'just now';
    }
}
