<?php
require_once __DIR__ . '/middleware.php';
requireRole(['Admin']);
require_once __DIR__ . '/menu_helpers.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    menuJsonResponse(['success' => false, 'message' => 'Method not allowed'], 405);
}

$input = menuGetRequestInput();
$rawId = isset($input['id']) ? trim((string) $input['id']) : '';
if ($rawId === '' || !ctype_digit($rawId) || (int) $rawId <= 0) {
    menuJsonResponse(['success' => false, 'message' => 'Missing or invalid id'], 400);
}
$id = (int) $rawId;

$hasAvailable = array_key_exists('is_available', $input) && trim((string) $input['is_available']) !== '';
$is_available = null;
if ($hasAvailable) {
    $is_available = menuParseBoolFlag($input['is_available']);
    if ($is_available === null) {
        menuJsonResponse(['success' => false, 'message' => 'Invalid is_available value'], 400);
    }
}

try {
    $sel = $pdo->prepare('SELECT is_available FROM menu_items WHERE id = ?');
    $sel->execute([$id]);
    $row = $sel->fetch(PDO::FETCH_ASSOC);
    if (!$row) {
        menuJsonResponse(['success' => false, 'message' => 'Item not found'], 404);
    }

    if ($is_available === null) {
        $is_available = ((int) $row['is_available'] === 1) ? 0 : 1;
    }

    $upd = $pdo->prepare('UPDATE menu_items SET is_available = ? WHERE id = ?');
    $upd->execute([$is_available, $id]);

    menuJsonResponse([
        'success' => true,
        'message' => 'Availability updated',
        'id' => $id,
        'is_available' => $is_available
    ], 200);
} catch (PDOException $e) {
    menuJsonResponse(['success' => false, 'message' => 'DB error', 'error' => $e->getMessage()], 500);
}
