<?php
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/review_helpers.php';

try {
    ensureFoodReviewsSchema($pdo);
    echo json_encode([
        'success' => true,
        'message' => 'food_reviews table and menu_items rating/review_count columns are ready.'
    ]);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'message' => 'Schema update failed: ' . $e->getMessage()
    ]);
}
