<?php
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/menu_helpers.php';

$input = menuGetRequestInput();
$cart_item_id = isset($input['cart_item_id']) ? (int) $input['cart_item_id'] : 0;
$action = trim((string) ($input['action'] ?? ''));

if ($cart_item_id <= 0 || !in_array($action, ['increase', 'decrease'], true)) {
    echo json_encode(['success' => false, 'message' => 'Missing or invalid params']);
    exit;
}

if ($action === 'increase') {
    $check = $pdo->prepare('
        SELECT ci.quantity, m.stock, m.is_available
        FROM cart_items ci
        JOIN menu_items m ON m.id = ci.menu_item_id
        WHERE ci.id = ?
    ');
    $check->execute([$cart_item_id]);
    $row = $check->fetch(PDO::FETCH_ASSOC);

    if (!$row || (int) $row['is_available'] === 0) {
        echo json_encode(['success' => false, 'message' => 'Item is unavailable']);
        exit;
    }

    if ((int) $row['quantity'] < (int) $row['stock']) {
        $pdo->prepare('UPDATE cart_items SET quantity = quantity + 1 WHERE id = ?')
            ->execute([$cart_item_id]);
    } else {
        echo json_encode(['success' => false, 'message' => 'Maximum stock reached']);
        exit;
    }
} elseif ($action === 'decrease') {
    $pdo->prepare('UPDATE cart_items SET quantity = quantity - 1 WHERE id = ? AND quantity > 1')
        ->execute([$cart_item_id]);
}

echo json_encode(['success' => true]);
