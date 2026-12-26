<?php
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/menu_helpers.php';
require_once __DIR__ . '/review_helpers.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    menuJsonResponse(['success' => false, 'message' => 'Method not allowed'], 405);
}

$baseUrl = menuGetBaseUrl();

try {
    ensureFoodReviewsMenuColumns($pdo);

    $stmt = $pdo->query("SELECT id, name, description, price, category, image_url, is_available, stock, rating, review_count, created_at FROM menu_items ORDER BY id DESC");
    $items = $stmt->fetchAll(PDO::FETCH_ASSOC);

    foreach ($items as &$item) {
        $item['is_available'] = (string) ((int) ($item['is_available'] ?? 0));
        $item['image_full'] = menuBuildImageFullUrl($item['image_url'] ?? '', $baseUrl);
        $item['rating'] = $item['rating'] !== null ? (float) $item['rating'] : null;
        $item['review_count'] = (int) ($item['review_count'] ?? 0);
    }
    unset($item);

    menuJsonResponse(['success' => true, 'data' => $items], 200);
} catch (PDOException $e) {
    menuJsonResponse(['success' => false, 'message' => 'DB error: ' . $e->getMessage()], 500);
}
