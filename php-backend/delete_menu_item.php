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
    menuJsonResponse(['success' => false, 'message' => "Missing or invalid 'id'"], 400);
}
$id = (int) $rawId;

try {
    $stmt = $pdo->prepare('SELECT image_url FROM menu_items WHERE id = ?');
    $stmt->execute([$id]);
    $row = $stmt->fetch(PDO::FETCH_ASSOC);
    if (!$row) {
        menuJsonResponse(['success' => false, 'message' => 'Item not found'], 404);
    }
    $oldImage = $row['image_url'] ?? '';

    $del = $pdo->prepare('DELETE FROM menu_items WHERE id = ?');
    $del->execute([$id]);

    if ($del->rowCount() === 0) {
        menuJsonResponse(['success' => false, 'message' => 'Item not found'], 404);
    }

    menuDeleteLocalImage($oldImage, __DIR__);

    menuJsonResponse(['success' => true, 'message' => 'Item deleted successfully', 'id' => $id], 200);
} catch (PDOException $e) {
    if ($e->getCode() === '23000') {
        menuJsonResponse([
            'success' => false,
            'message' => 'Cannot delete item because it is referenced by existing orders or bookings. Mark it unavailable instead.'
        ], 409);
    }
    menuJsonResponse(['success' => false, 'message' => 'DB error', 'error' => $e->getMessage()], 500);
}
