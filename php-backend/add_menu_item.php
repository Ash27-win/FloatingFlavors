<?php
require_once __DIR__ . '/middleware.php';
requireRole(['Admin']);
require_once __DIR__ . '/menu_helpers.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    menuJsonResponse(['success' => false, 'message' => 'Method not allowed'], 405);
}

$baseUrl = menuGetBaseUrl();
$input = menuGetRequestInput();

$name = trim((string) ($input['name'] ?? ''));
$description = trim((string) ($input['description'] ?? ''));
$price = $input['price'] ?? null;
$category = trim((string) ($input['category'] ?? ''));

$rawAvailable = $input['is_available'] ?? 1;
$isAvailable = menuParseBoolFlag($rawAvailable);
if ($isAvailable === null) {
    menuJsonResponse(['success' => false, 'message' => 'Invalid is_available value'], 400);
}

if ($name === '' || $price === null || !is_numeric($price) || (float) $price < 0) {
    menuJsonResponse(['success' => false, 'message' => 'Name and non-negative numeric price required'], 400);
}
$price = number_format((float) $price, 2, '.', '');

$rawStock = isset($input['stock']) ? trim((string) $input['stock']) : '';
$stock = 50;
if ($rawStock !== '') {
    if (!is_numeric($rawStock) || (int) $rawStock < 0) {
        menuJsonResponse(['success' => false, 'message' => 'Stock must be a non-negative integer'], 400);
    }
    $stock = (int) $rawStock;
}

if ($stock === 0) {
    $isAvailable = 0;
}

$uploadedFile = menuFindUploadedFile();
$validatedExt = null;
if ($uploadedFile !== null) {
    $validatedExt = menuValidateUploadedImage($uploadedFile, 4 * 1024 * 1024);
}

$relativePath = '';

try {
    if ($uploadedFile !== null && $validatedExt !== null) {
        $relativePath = menuSaveUploadedImage($uploadedFile, $validatedExt, __DIR__);
    }

    $stmt = $pdo->prepare('INSERT INTO menu_items (name, description, price, category, image_url, is_available, stock) VALUES (?, ?, ?, ?, ?, ?, ?)');
    $stmt->execute([$name, $description, $price, $category, $relativePath, $isAvailable, $stock]);

    $newId = (int) $pdo->lastInsertId();
    $imageFull = menuBuildImageFullUrl($relativePath, $baseUrl);

    menuJsonResponse([
        'success' => true,
        'message' => 'Menu item added',
        'id' => $newId,
        'image_url' => $relativePath,
        'image_relative' => $relativePath,
        'image_full' => $imageFull,
        'stock' => $stock,
        'is_available' => $isAvailable
    ], 200);
} catch (PDOException $e) {
    if ($relativePath !== '') {
        menuDeleteLocalImage($relativePath, __DIR__);
    }
    menuJsonResponse(['success' => false, 'message' => 'DB insert failed: ' . $e->getMessage()], 500);
}
