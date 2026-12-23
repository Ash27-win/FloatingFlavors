<?php
require_once "middleware.php"; // Auth
header("Content-Type: application/json");

// 1. Verify Role
$user_id = $GLOBALS['AUTH_USER_ID'] ?? 0;
$role = $GLOBALS['AUTH_ROLE'] ?? '';

if ($user_id <= 0 || $role !== 'Delivery') {
    http_response_code(403);
    echo json_encode(['success' => false, 'message' => 'Delivery Partner access only']);
    exit;
}

try {
    // 1. Identify Document Type (supporting both Android 'id' and generic 'type')
    $document_type = strtoupper($_POST['type'] ?? $_POST['document_type'] ?? '');
    
    // Map Android single category to Backend SubTypes so it correctly replaces old DB rows
    if ($document_type === 'DRIVER_LICENSE') $document_type = 'LICENSE_FRONT';
    if ($document_type === 'AADHAAR') $document_type = 'AADHAR_FRONT';
    if ($document_type === 'VEHICLE_INSURANCE') $document_type = 'INSURANCE';

    // Strict allowed types lookup
    $allowed_types = [
        'VEHICLE_RC', 'LICENSE_FRONT', 'LICENSE_BACK', 'AADHAR_FRONT', 'AADHAR_BACK', 'INSURANCE', 'GENERAL'
    ];

    if (!in_array($document_type, $allowed_types)) {
        echo json_encode(['success' => false, 'message' => 'Invalid document type: ' . $document_type]);
        exit;
    }

    // 2. Identify File Key (Android uses 'file')
    $fileKey = null;
    if (isset($_FILES['file'])) $fileKey = 'file';
    else if (isset($_FILES['document'])) $fileKey = 'document';

    if (!$fileKey || $_FILES[$fileKey]['error'] !== UPLOAD_ERR_OK) {
        echo json_encode(['success' => false, 'message' => 'No file uploaded or upload error']);
        exit;
    }

    // Strict Backend File Validation
    $size = $_FILES[$fileKey]['size'];
    $finfo = finfo_open(FILEINFO_MIME_TYPE);
    $mime = finfo_file($finfo, $_FILES[$fileKey]['tmp_name']);
    finfo_close($finfo);

    $isPdf = ($mime === 'application/pdf');
    $isImg = in_array($mime, ['image/jpeg', 'image/png', 'image/webp']);

    if (!$isPdf && !$isImg) {
        http_response_code(400);
        echo json_encode(['success' => false, 'message' => 'Invalid file format. Only PDF, JPG, PNG, WEBP allowed.']);
        exit;
    }
    
    if ($isPdf && $size > 10 * 1024 * 1024) {
        http_response_code(400);
        echo json_encode(['success' => false, 'message' => 'PDF exceeds 10MB limit.']);
        exit;
    }
    
    if ($isImg && $size > 5 * 1024 * 1024) {
        http_response_code(400);
        echo json_encode(['success' => false, 'message' => 'Image exceeds 5MB limit.']);
        exit;
    }

    // 3. Handle Replacement (Delete Old Physical File & Record)
    // We fetch any existing document for this user and type regardless of its current path/extension
    $stmt = $pdo->prepare("SELECT id, document_path FROM delivery_documents WHERE user_id = ? AND document_type = ?");
    $stmt->execute([$user_id, $document_type]);
    $existing = $stmt->fetch();

    if ($existing) {
        $oldPath = $existing['document_path'];
        if (!empty($oldPath) && file_exists($oldPath)) {
            unlink($oldPath); // Physically delete the old file (could be .jpg, .pdf, etc.)
        }
        // Delete the DB record to make room for a fresh one with new extension/path
        $delStmt = $pdo->prepare("DELETE FROM delivery_documents WHERE id = ?");
        $delStmt->execute([$existing['id']]);
    }

    // 4. Save New File
    $uploadDir = 'uploads/delivery_docs/' . $user_id . '/';
    if (!is_dir($uploadDir)) {
        mkdir($uploadDir, 0755, true);
    }

    $fileExt = strtolower(pathinfo($_FILES[$fileKey]['name'], PATHINFO_EXTENSION));
    if (empty($fileExt)) {
        // Fallback extension based on common types if missing
        $mime = $_FILES[$fileKey]['type'];
        if (strpos($mime, 'pdf') !== false) $fileExt = 'pdf';
        else if (strpos($mime, 'png') !== false) $fileExt = 'png';
        else $fileExt = 'jpg';
    }

    $fileName = $document_type . '_' . time() . '.' . $fileExt;
    $targetPath = $uploadDir . $fileName;

    if (move_uploaded_file($_FILES[$fileKey]['tmp_name'], $targetPath)) {
        // 5. Insert New Database Record
        $stmt = $pdo->prepare("INSERT INTO delivery_documents (user_id, document_type, document_path, status, uploaded_at) VALUES (?, ?, ?, 'PENDING', CURRENT_TIMESTAMP)");
        $stmt->execute([$user_id, $document_type, $targetPath]);

        // 6. Generate Dynamic Absolute URL
        $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
        $host = $_SERVER['HTTP_HOST'];
        $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
        $fullUrl = $protocol . $host . $scriptDir . '/' . ltrim($targetPath, '/');

        echo json_encode([
            'success' => true,
            'message' => 'Document uploaded and old version replaced successfully',
            'document_url' => $fullUrl
        ]);
    } else {
        throw new Exception("Failed to save file on server");
    }

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['success' => false, 'message' => 'Upload failed', 'error' => $e->getMessage()]);
}
?>
