<?php
require_once __DIR__ . '/middleware.php';
require_once __DIR__ . '/menu_helpers.php';

$input = menuGetRequestInput();
$user_id = isset($input['user_id']) ? (int) $input['user_id'] : 0;
if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User') {
    $user_id = (int) ($GLOBALS['AUTH_USER_ID'] ?? 0);
}
$menu_item_id = isset($input['menu_item_id']) ? (int) $input['menu_item_id'] : 0;

if ($user_id <= 0 || $menu_item_id <= 0) {
    echo json_encode(['success' => false, 'message' => 'Missing params']);
    exit;
}

/* 1. Check authoritative menu item price & stock */
$stockStmt = $pdo->prepare('SELECT price, stock, is_available FROM menu_items WHERE id = ?');
$stockStmt->execute([$menu_item_id]);
$menuItem = $stockStmt->fetch(PDO::FETCH_ASSOC);

if (!$menuItem || (int) $menuItem['is_available'] === 0 || (int) $menuItem['stock'] <= 0) {
    echo json_encode(['success' => false, 'message' => 'Item out of stock!']);
    exit;
}

$authoritativePrice = $menuItem['price'];

/* 2. Find or create cart */
$stmt = $pdo->prepare('SELECT id FROM cart WHERE user_id = ?');
$stmt->execute([$user_id]);
$cart = $stmt->fetch(PDO::FETCH_ASSOC);

if (!$cart) {
    $pdo->prepare('INSERT INTO cart (user_id) VALUES (?)')->execute([$user_id]);
    $cart_id = $pdo->lastInsertId();
} else {
    $cart_id = $cart['id'];
}

/* 3. Add or increment item */
$stmt = $pdo->prepare('SELECT id, quantity FROM cart_items WHERE cart_id = ? AND menu_item_id = ?');
$stmt->execute([$cart_id, $menu_item_id]);
$item = $stmt->fetch(PDO::FETCH_ASSOC);

if ($item) {
    if ((int) $item['quantity'] >= (int) $menuItem['stock']) {
        echo json_encode(['success' => false, 'message' => 'Maximum stock reached!']);
        exit;
    }
    $pdo->prepare('UPDATE cart_items SET quantity = quantity + 1, price = ? WHERE id = ?')
        ->execute([$authoritativePrice, $item['id']]);
} else {
    $pdo->prepare('INSERT INTO cart_items (cart_id, menu_item_id, quantity, price) VALUES (?, ?, 1, ?)')
        ->execute([$cart_id, $menu_item_id, $authoritativePrice]);
}

echo json_encode(['success' => true, 'message' => 'Item added']);
