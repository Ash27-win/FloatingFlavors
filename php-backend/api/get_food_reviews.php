<?php
require_once __DIR__ . '/../config.php';
require_once __DIR__ . '/../menu_helpers.php';
require_once __DIR__ . '/../review_helpers.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    menuJsonResponse(['success' => false, 'message' => 'Method not allowed'], 405);
}

$rawMenuItemId = isset($_GET['menu_item_id']) ? trim((string) $_GET['menu_item_id']) : '';
if ($rawMenuItemId === '' || !ctype_digit($rawMenuItemId) || (int) $rawMenuItemId <= 0) {
    menuJsonResponse(['success' => false, 'message' => 'Valid menu_item_id is required'], 400);
}
$menuItemId = (int) $rawMenuItemId;

$filter = isset($_GET['filter']) && trim((string) $_GET['filter']) !== ''
    ? strtolower(trim((string) $_GET['filter']))
    : 'all';
if (!in_array($filter, ['all', 'positive', 'critical'], true)) {
    menuJsonResponse(['success' => false, 'message' => 'Invalid filter. Allowed: all, positive, critical'], 400);
}

$limit = isset($_GET['limit']) && is_numeric($_GET['limit']) ? (int) $_GET['limit'] : 10;
$limit = max(1, min(100, $limit));

$offset = isset($_GET['offset']) && is_numeric($_GET['offset']) ? (int) $_GET['offset'] : 0;
$offset = max(0, $offset);

try {
    ensureFoodReviewsSchema($pdo);

    $itemStmt = $pdo->prepare('SELECT id FROM menu_items WHERE id = ? LIMIT 1');
    $itemStmt->execute([$menuItemId]);
    if (!$itemStmt->fetch(PDO::FETCH_ASSOC)) {
        menuJsonResponse(['success' => false, 'message' => 'Menu item not found'], 404);
    }

    $statsStmt = $pdo->prepare('
        SELECT
            COUNT(*) AS total_reviews,
            COALESCE(ROUND(AVG(rating), 1), 0) AS average_rating,
            COALESCE(SUM(CASE WHEN rating >= 3 THEN 1 ELSE 0 END), 0) AS positive_count,
            COALESCE(SUM(CASE WHEN rating <= 2 THEN 1 ELSE 0 END), 0) AS critical_count
        FROM food_reviews
        WHERE menu_item_id = ?
    ');
    $statsStmt->execute([$menuItemId]);
    $stats = $statsStmt->fetch(PDO::FETCH_ASSOC);

    $filterClause = '';
    if ($filter === 'positive') {
        $filterClause = ' AND r.rating >= 3';
    } elseif ($filter === 'critical') {
        $filterClause = ' AND r.rating <= 2';
    }

    $reviewsSql = "
        SELECT
            r.id,
            r.user_id,
            u.name AS user_name,
            r.rating,
            r.comment,
            r.created_at
        FROM food_reviews r
        JOIN users u ON u.id = r.user_id
        WHERE r.menu_item_id = :menu_item_id
        $filterClause
        ORDER BY r.created_at DESC, r.id DESC
        LIMIT :limit OFFSET :offset
    ";
    $reviewsStmt = $pdo->prepare($reviewsSql);
    $reviewsStmt->bindValue(':menu_item_id', $menuItemId, PDO::PARAM_INT);
    $reviewsStmt->bindValue(':limit', $limit, PDO::PARAM_INT);
    $reviewsStmt->bindValue(':offset', $offset, PDO::PARAM_INT);
    $reviewsStmt->execute();
    $rows = $reviewsStmt->fetchAll(PDO::FETCH_ASSOC);

    $reviews = [];
    foreach ($rows as $row) {
        $reviews[] = [
            'id' => (int) $row['id'],
            'user_id' => (int) $row['user_id'],
            'user_name' => $row['user_name'] ?? 'Customer',
            'rating' => (int) $row['rating'],
            'comment' => $row['comment'],
            'created_at' => $row['created_at'],
            'time_ago' => reviewFormatTimeAgo($row['created_at'] ?? null),
        ];
    }

    menuJsonResponse([
        'success' => true,
        'average_rating' => (float) ($stats['average_rating'] ?? 0),
        'total_reviews' => (int) ($stats['total_reviews'] ?? 0),
        'positive_count' => (int) ($stats['positive_count'] ?? 0),
        'critical_count' => (int) ($stats['critical_count'] ?? 0),
        'reviews' => $reviews,
    ], 200);
} catch (PDOException $e) {
    menuJsonResponse(['success' => false, 'message' => 'DB error: ' . $e->getMessage()], 500);
}
