<?php
// menu_helpers.php - Shared helpers for admin/public menu endpoints

/**
 * Send a JSON response with an HTTP status code and exit.
 */
function menuJsonResponse(array $data, int $code = 200): void {
    http_response_code($code);
    echo json_encode($data);
    exit;
}

/**
 * Build the API base URL ending with a trailing slash.
 */
function menuGetBaseUrl(): string {
    $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? 'https' : 'http';
    $host = $_SERVER['HTTP_HOST'] ?? 'localhost';
    $scriptDir = rtrim(dirname($_SERVER['SCRIPT_NAME'] ?? ''), '/\\');
    return rtrim($protocol . '://' . $host . $scriptDir, '/') . '/';
}

/**
 * Normalize an image path or URL into a full reachable URL without duplicating base paths.
 */
function menuBuildImageFullUrl(?string $img, string $baseUrl): string {
    $img = trim((string) $img);
    if ($img === '' || $img === '0') {
        return '';
    }

    if (preg_match('#^https?://#i', $img)) {
        if (strpos($img, '://localhost') !== false || strpos($img, '://127.0.0.1') !== false) {
            $parsed = parse_url($img);
            $path = isset($parsed['path']) ? ltrim($parsed['path'], '/') : '';
            $basePath = trim((string) parse_url($baseUrl, PHP_URL_PATH), '/');
            if ($basePath !== '' && strpos($path, $basePath . '/') === 0) {
                $path = substr($path, strlen($basePath) + 1);
            }
            return $baseUrl . $path;
        }
        return $img;
    }

    return $baseUrl . ltrim($img, '/\\');
}

/**
 * Read request fields from $_POST or a JSON request body.
 */
function menuGetRequestInput(): array {
    if (!empty($_POST)) {
        return $_POST;
    }
    $raw = file_get_contents('php://input');
    if ($raw !== false && trim($raw) !== '') {
        $decoded = json_decode($raw, true);
        if (is_array($decoded)) {
            return $decoded;
        }
    }
    return [];
}

/**
 * Parse boolean-like availability values ("true", "false", "1", "0", 1, 0, true, false).
 * Returns 0 or 1, or null if the value is invalid.
 */
function menuParseBoolFlag($value): ?int {
    if (is_bool($value)) {
        return $value ? 1 : 0;
    }
    if (is_int($value)) {
        return ($value === 0 || $value === 1) ? $value : null;
    }
    $str = strtolower(trim((string) $value));
    if ($str === '1' || $str === 'true' || $str === 'yes') {
        return 1;
    }
    if ($str === '0' || $str === 'false' || $str === 'no') {
        return 0;
    }
    return null;
}

/**
 * Find the first uploaded file from common field names.
 */
function menuFindUploadedFile(array $fieldNames = ['image', 'image_file', 'file', 'photo']): ?array {
    foreach ($fieldNames as $key) {
        if (isset($_FILES[$key]) && $_FILES[$key]['error'] !== UPLOAD_ERR_NO_FILE) {
            return $_FILES[$key];
        }
    }
    return null;
}

/**
 * Validate an uploaded menu image before moving it. Returns the target extension on success.
 * Calls menuJsonResponse on validation failure.
 */
function menuValidateUploadedImage(array $file, int $maxFileSize = 4194304): string {
    if ($file['error'] !== UPLOAD_ERR_OK) {
        if ($file['error'] === UPLOAD_ERR_INI_SIZE || $file['error'] === UPLOAD_ERR_FORM_SIZE) {
            $msg = 'Image exceeds server upload size limit';
        } elseif ($file['error'] === UPLOAD_ERR_PARTIAL) {
            $msg = 'Image upload was interrupted (partial upload). Please retry or use a smaller image.';
        } else {
            $msg = 'File upload error: ' . $file['error'];
        }
        menuJsonResponse(['success' => false, 'message' => $msg], 400);
    }

    $tmpPath = $file['tmp_name'] ?? '';
    if ($tmpPath === '' || !is_uploaded_file($tmpPath)) {
        menuJsonResponse(['success' => false, 'message' => 'Invalid uploaded file'], 400);
    }

    $fileSize = filesize($tmpPath);
    if ($fileSize === false || $fileSize > $maxFileSize) {
        menuJsonResponse([
            'success' => false,
            'message' => 'File too large. Max ' . ($maxFileSize / 1024 / 1024) . ' MB'
        ], 400);
    }

    $finfo = finfo_open(FILEINFO_MIME_TYPE);
    $mime = $finfo ? finfo_file($finfo, $tmpPath) : '';
    if ($finfo) {
        finfo_close($finfo);
    }

    $mimeToExt = [
        'image/jpeg' => '.jpg',
        'image/png'  => '.png',
        'image/webp' => '.webp',
    ];
    if (!isset($mimeToExt[$mime])) {
        menuJsonResponse(['success' => false, 'message' => 'Invalid file type. Allowed jpeg, png, webp'], 400);
    }

    return $mimeToExt[$mime];
}

/**
 * Move a validated uploaded image into uploads/menu/ and return its relative path.
 */
function menuSaveUploadedImage(array $file, string $ext, string $baseDir): string {
    $subDir = 'uploads/menu/';
    $targetDir = rtrim($baseDir, '/\\') . DIRECTORY_SEPARATOR . 'uploads' . DIRECTORY_SEPARATOR . 'menu' . DIRECTORY_SEPARATOR;
    if (!is_dir($targetDir) && !@mkdir($targetDir, 0755, true)) {
        menuJsonResponse(['success' => false, 'message' => 'Failed to create upload directory'], 500);
    }

    $origName = pathinfo($file['name'] ?? 'menu', PATHINFO_FILENAME);
    $safe = preg_replace('/[^A-Za-z0-9_-]/', '_', $origName);
    $unique = time() . '_' . bin2hex(random_bytes(5));
    $fileName = preg_replace('/[^A-Za-z0-9._-]/', '_', $unique . '_' . $safe . $ext);
    $dest = $targetDir . $fileName;

    if (!move_uploaded_file($file['tmp_name'], $dest)) {
        menuJsonResponse(['success' => false, 'message' => 'Failed to save uploaded file'], 500);
    }
    @chmod($dest, 0644);

    return $subDir . $fileName;
}

/**
 * Safely delete an old local image only if it resides inside uploads/.
 */
function menuDeleteLocalImage(?string $relativePath, string $baseDir): void {
    $relativePath = ltrim(trim((string) $relativePath), '/\\');
    if ($relativePath === '' || strpos($relativePath, 'uploads/') !== 0 || strpos($relativePath, '..') !== false) {
        return;
    }
    $fullPath = rtrim($baseDir, '/\\') . DIRECTORY_SEPARATOR . str_replace('/', DIRECTORY_SEPARATOR, $relativePath);
    if (is_file($fullPath)) {
        @unlink($fullPath);
    }
}
