<?php
require_once __DIR__ . '/../middleware.php';
require_once __DIR__ . '/../menu_helpers.php';
require_once __DIR__ . '/../review_helpers.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    menuJsonResponse(['success' => false, 'message' => 'Method not allowed'], 405);
}

$input = menuGetRequestInput();

$rawMenuItemId = isset($input['menu_item_id']) ? trim((string) $input['menu_item_id']) : '';
$rawUserId = isset($input['user_id']) ? trim((string) $input['user_id']) : '';
if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User') {
    $rawUserId = (string) ((int) ($GLOBALS['AUTH_USER_ID'] ?? 0));
}
$rawRating = isset($input['rating']) ? trim((string) $input['rating']) : '';
$comment = array_key_exists('comment', $input) ? trim((string) $input['comment']) : null;
$comment = ($comment === '') ? null : $comment;

$rawOrderId = isset($input['order_id']) ? trim((string) $input['order_id']) : '';
$orderId = null;
if ($rawOrderId !== '') {
    if (!ctype_digit($rawOrderId) || (int) $rawOrderId <= 0) {
        menuJsonResponse(['success' => false, 'message' => 'Invalid order_id'], 400);
    }
    $orderId = (int) $rawOrderId;
}

if ($rawMenuItemId === '' || !ctype_digit($rawMenuItemId) || (int) $rawMenuItemId <= 0) {
    menuJsonResponse(['success' => false, 'message' => 'Valid menu_item_id is required'], 400);
}
if ($rawUserId === '' || !ctype_digit($rawUserId) || (int) $rawUserId <= 0) {
    menuJsonResponse(['success' => false, 'message' => 'Valid user_id is required'], 400);
}
if ($rawRating === '' || !ctype_digit($rawRating) || (int) $rawRating < 1 || (int) $rawRating > 5) {
    menuJsonResponse(['success' => false, 'message' => 'Rating must be an integer between 1 and 5'], 400);
}

$menuItemId = (int) $rawMenuItemId;
$userId = (int) $rawUserId;
$rating = (int) $rawRating;

try {
    ensureFoodReviewsSchema($pdo);

    $itemStmt = $pdo->prepare('SELECT id FROM menu_items WHERE id = ? LIMIT 1');
    $itemStmt->execute([$menuItemId]);
    if (!$itemStmt->fetch(PDO::FETCH_ASSOC)) {
        menuJsonResponse(['success' => false, 'message' => 'Menu item not found'], 404);
    }

    $userStmt = $pdo->prepare('SELECT id FROM users WHERE id = ? LIMIT 1');
    $userStmt->execute([$userId]);
    if (!$userStmt->fetch(PDO::FETCH_ASSOC)) {
        menuJsonResponse(['success' => false, 'message' => 'User not found'], 404);
    }

    $pdo->beginTransaction();

    $insStmt = $pdo->prepare('
        INSERT INTO food_reviews (menu_item_id, user_id, order_id, rating, comment)
        VALUES (?, ?, ?, ?, ?)
    ');
    $insStmt->execute([$menuItemId, $userId, $orderId, $rating, $comment]);

    $aggStmt = $pdo->prepare('
        SELECT
            COALESCE(ROUND(AVG(rating), 1), 0) AS average_rating,
            COUNT(*) AS total_reviews
        FROM food_reviews
        WHERE menu_item_id = ?
    ');
    $aggStmt->execute([$menuItemId]);
    $agg = $aggStmt->fetch(PDO::FETCH_ASSOC);

    $avgRating = (float) ($agg['average_rating'] ?? 0);
    $totalReviews = (int) ($agg['total_reviews'] ?? 0);

    $updMenuStmt = $pdo->prepare('UPDATE menu_items SET rating = ?, review_count = ? WHERE id = ?');
    $updMenuStmt->execute([$avgRating, $totalReviews, $menuItemId]);

    $pdo->commit();

    menuJsonResponse([
        'success' => true,
        'message' => 'Review submitted',
        'average_rating' => $avgRating,
        'total_reviews' => $totalReviews,
    ], 200);
} catch (PDOException $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    if ($e->getCode() === '23000') {
        menuJsonResponse([
            'success' => false,
            'message' => 'Duplicate review for this item and order'
        ], 409);
    }
    menuJsonResponse(['success' => false, 'message' => 'DB error: ' . $e->getMessage()], 500);
}
