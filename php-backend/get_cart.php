<?php
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/menu_helpers.php';

$user_id = isset($_GET['user_id']) ? (int) $_GET['user_id'] : 0;
if ($user_id <= 0) {
    echo json_encode(['success' => false, 'message' => 'User required']);
    exit;
}

$baseUrl = menuGetBaseUrl();

/* Get cart */
$stmt = $pdo->prepare('SELECT id FROM cart WHERE user_id = ?');
$stmt->execute([$user_id]);
$cart = $stmt->fetch(PDO::FETCH_ASSOC);

if (!$cart) {
    echo json_encode(['success' => true, 'items' => [], 'total' => 0]);
    exit;
}

/* Get items */
$stmt = $pdo->prepare('
    SELECT 
        ci.id AS cart_item_id,
        ci.menu_item_id,
        m.name,
        m.image_url,
        m.stock,
        m.is_available,
        ci.quantity,
        m.price AS price,
        (ci.quantity * m.price) AS subtotal
    FROM cart_items ci
    JOIN menu_items m ON m.id = ci.menu_item_id
    WHERE ci.cart_id = ?
');
$stmt->execute([$cart['id']]);
$items = $stmt->fetchAll(PDO::FETCH_ASSOC);

foreach ($items as &$item) {
    $item['image_full'] = menuBuildImageFullUrl($item['image_url'] ?? '', $baseUrl);
}
unset($item);

$total = array_sum(array_column($items, 'subtotal'));

echo json_encode([
    'success' => true,
    'items' => $items,
    'total' => $total
]);
