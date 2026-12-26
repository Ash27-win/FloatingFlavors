<?php
// update_menu_item.php (PDO version)
// Supports multipart/form-data (with optional image upload) and application/json

require_once __DIR__ . '/middleware.php';
requireRole(['Admin']);
require_once __DIR__ . '/menu_helpers.php';

function logUpdateMenuDebug(string $stage, array $context = []): void {
    $entry = [
        'time' => date('Y-m-d H:i:s'),
        'stage' => $stage,
        'method' => $_SERVER['REQUEST_METHOD'] ?? '',
        'content_type' => $_SERVER['CONTENT_TYPE'] ?? '',
        'context' => $context,
    ];
    @file_put_contents(__DIR__ . '/debug_update_menu.log', json_encode($entry) . PHP_EOL, FILE_APPEND);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    logUpdateMenuDebug('method_not_allowed');
    menuJsonResponse(['success' => false, 'message' => 'Method not allowed'], 405);
}

$baseUrl = menuGetBaseUrl();
$input = menuGetRequestInput();

logUpdateMenuDebug('request_received', [
    'post_keys' => array_keys($_POST),
    'input_keys' => array_keys($input),
    'files' => array_map(static function ($f) {
        return ['name' => $f['name'] ?? '', 'size' => $f['size'] ?? 0, 'error' => $f['error'] ?? -1];
    }, $_FILES),
]);

$idRaw = $input['id'] ?? $input['menu_item_id'] ?? $input['item_id'] ?? '';
$id = trim((string) $idRaw);
if ($id === '' || !ctype_digit($id) || (int) $id <= 0) {
    logUpdateMenuDebug('invalid_id', ['id' => $id]);
    menuJsonResponse(['success' => false, 'message' => 'Invalid or missing id'], 400);
}
$id = (int) $id;

$name = array_key_exists('name', $input) ? trim((string) $input['name']) : null;
$description = array_key_exists('description', $input) ? trim((string) $input['description']) : null;
$price = array_key_exists('price', $input) ? trim((string) $input['price']) : null;
$category = array_key_exists('category', $input) ? trim((string) $input['category']) : null;
$rawAvailable = array_key_exists('is_available', $input)
    ? trim((string) $input['is_available'])
    : (array_key_exists('available', $input) ? trim((string) $input['available']) : null);
$rawStock = array_key_exists('stock', $input)
    ? trim((string) $input['stock'])
    : (array_key_exists('stock_count', $input)
        ? trim((string) $input['stock_count'])
        : (array_key_exists('quantity', $input) ? trim((string) $input['quantity']) : null));

// Validate all scalar fields BEFORE moving or deleting any image files
$fields = [];
$params = [];

if ($name !== null) {
    if ($name === '') {
        menuJsonResponse(['success' => false, 'message' => 'Name cannot be empty'], 400);
    }
    $fields[] = 'name = ?';
    $params[] = $name;
}

if ($description !== null) {
    $fields[] = 'description = ?';
    $params[] = $description;
}

if ($price !== null) {
    if ($price === '' || !is_numeric($price) || (float) $price < 0) {
        menuJsonResponse(['success' => false, 'message' => 'Price must be a non-negative number'], 400);
    }
    $fields[] = 'price = ?';
    $params[] = number_format((float) $price, 2, '.', '');
}

if ($category !== null) {
    $fields[] = 'category = ?';
    $params[] = $category;
}

$explicitAvailable = null;
if ($rawAvailable !== null && $rawAvailable !== '') {
    $parsedAvail = menuParseBoolFlag($rawAvailable);
    if ($parsedAvail === null) {
        menuJsonResponse(['success' => false, 'message' => 'Invalid is_available value'], 400);
    }
    $explicitAvailable = $parsedAvail;
    $fields[] = 'is_available = ?';
    $params[] = $explicitAvailable;
}

$parsedStock = null;
if ($rawStock !== null && $rawStock !== '') {
    if (!is_numeric($rawStock) || (int) $rawStock < 0) {
        menuJsonResponse(['success' => false, 'message' => 'Stock must be a non-negative integer'], 400);
    }
    $parsedStock = (int) $rawStock;
    $fields[] = 'stock = ?';
    $params[] = $parsedStock;
}

// Validate uploaded image (if any) before touching the DB or existing files
$uploadedFile = menuFindUploadedFile();
$validatedExt = null;
if ($uploadedFile !== null) {
    $validatedExt = menuValidateUploadedImage($uploadedFile, 4 * 1024 * 1024);
}

$newRelativeImage = null;

try {
    $sel = $pdo->prepare('SELECT image_url, is_available, stock FROM menu_items WHERE id = ?');
    $sel->execute([$id]);
    $row = $sel->fetch(PDO::FETCH_ASSOC);
    if (!$row) {
        menuJsonResponse(['success' => false, 'message' => 'Item not found'], 404);
    }
    $existingImageUrl = $row['image_url'] ?? '';

    // Keep availability in sync with stock if is_available was not explicitly passed
    if ($parsedStock !== null && $explicitAvailable === null) {
        if ($parsedStock === 0 && (int) $row['is_available'] !== 0) {
            $fields[] = 'is_available = ?';
            $params[] = 0;
        } elseif ($parsedStock > 0 && (int) $row['is_available'] === 0) {
            $fields[] = 'is_available = ?';
            $params[] = 1;
        }
    }

    if ($uploadedFile !== null && $validatedExt !== null) {
        $newRelativeImage = menuSaveUploadedImage($uploadedFile, $validatedExt, __DIR__);
        $fields[] = 'image_url = ?';
        $params[] = $newRelativeImage;
    }

    if (empty($fields)) {
        menuJsonResponse(['success' => false, 'message' => 'No fields to update'], 400);
    }

    $params[] = $id;
    $sql = 'UPDATE menu_items SET ' . implode(', ', $fields) . ' WHERE id = ?';
    $upd = $pdo->prepare($sql);
    $upd->execute($params);

    // Only delete the old local image AFTER the DB update succeeds
    if ($newRelativeImage !== null) {
        menuDeleteLocalImage($existingImageUrl, __DIR__);
    }

    $finalImage = $newRelativeImage !== null ? $newRelativeImage : $existingImageUrl;
    $imageFull = menuBuildImageFullUrl($finalImage, $baseUrl);

    logUpdateMenuDebug('success', [
        'id' => $id,
        'fields' => $fields,
        'image_url' => $finalImage,
    ]);

    menuJsonResponse([
        'success' => true,
        'message' => 'Item updated successfully',
        'id' => $id,
        'image_url' => $finalImage,
        'image_full' => $imageFull,
        'stock' => $parsedStock !== null ? $parsedStock : (int) $row['stock'],
        'is_available' => $explicitAvailable !== null
            ? $explicitAvailable
            : ($parsedStock === 0 ? 0 : ($parsedStock !== null && $parsedStock > 0 && (int) $row['is_available'] === 0 ? 1 : (int) $row['is_available']))
    ], 200);

} catch (PDOException $e) {
    if ($newRelativeImage !== null) {
        menuDeleteLocalImage($newRelativeImage, __DIR__);
    }
    logUpdateMenuDebug('pdo_error', ['error' => $e->getMessage()]);
    menuJsonResponse(['success' => false, 'message' => 'DB error', 'error' => $e->getMessage()], 500);
} catch (Exception $e) {
    if ($newRelativeImage !== null) {
        menuDeleteLocalImage($newRelativeImage, __DIR__);
    }
    logUpdateMenuDebug('server_error', ['error' => $e->getMessage()]);
    menuJsonResponse(['success' => false, 'message' => 'Server error', 'error' => $e->getMessage()], 500);
}
