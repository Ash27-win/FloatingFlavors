<?php
require_once "../../middleware.php"; // Auth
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
    // 2. Validate Inputs
    $document_type = $_POST['document_type'] ?? null;
    
    if (!$document_type) {
        echo json_encode(['success' => false, 'message' => 'document_type is required']);
        exit;
    }

    if (!isset($_FILES['document_file']) || $_FILES['document_file']['error'] !== UPLOAD_ERR_OK) {
        echo json_encode(['success' => false, 'message' => 'No file uploaded or upload error']);
        exit;
    }

    $finfo = finfo_open(FILEINFO_MIME_TYPE);
    $mime = finfo_file($finfo, $_FILES['document_file']['tmp_name']);
    finfo_close($finfo);
    $mimeToExt = [
        'application/pdf' => 'pdf',
        'image/jpeg' => 'jpg',
        'image/png' => 'png',
        'image/webp' => 'webp',
    ];
    if (!isset($mimeToExt[$mime])) {
        http_response_code(400);
        echo json_encode(['success' => false, 'message' => 'Invalid file format. Only PDF, JPG, PNG, WEBP allowed.']);
        exit;
    }
    if ($_FILES['document_file']['size'] > 10 * 1024 * 1024) {
        http_response_code(400);
        echo json_encode(['success' => false, 'message' => 'File exceeds 10MB limit.']);
        exit;
    }
    $fileExt = $mimeToExt[$mime];

    // 3. Prep Directory
    $uploadDir = "../../uploads/documents/";
    if (!is_dir($uploadDir)) {
        mkdir($uploadDir, 0755, true);
    }

    // 4. Handle Old File Deletion (STRICT REQUIREMENT)
    $stmt = $pdo->prepare("SELECT document_path FROM delivery_documents WHERE user_id = ? AND document_type = ?");
    $stmt->execute([$user_id, $document_type]);
    $existing = $stmt->fetch();

    if ($existing && !empty($existing['document_path'])) {
        $oldFilePath = "../../" . ltrim($existing['document_path'], '/');
        if (file_exists($oldFilePath)) {
            @unlink($oldFilePath);
        }
    }

    // 5. Generate Unique Filename
    $fileName = strtolower($document_type) . '_' . $user_id . '_' . time() . '.' . $fileExt;
    $targetPath = $uploadDir . $fileName;

    // 6. Execute Upload
    if (move_uploaded_file($_FILES['document_file']['tmp_name'], $targetPath)) {
        $db_path = "uploads/documents/" . $fileName;
        
        // 7. Upsert Database (Enforced by UNIQUE constraint)
        $sql = "INSERT INTO delivery_documents (user_id, document_type, document_path, status) 
                VALUES (?, ?, ?, 'pending') 
                ON DUPLICATE KEY UPDATE 
                document_path = VALUES(document_path), 
                status = 'pending', 
                uploaded_at = CURRENT_TIMESTAMP";
        
        $stmt = $pdo->prepare($sql);
        $stmt->execute([$user_id, $document_type, $db_path]);

        // Generate FULL URL for response
        $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
        $host = $_SERVER['HTTP_HOST'];
        $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
        $baseDir = dirname(dirname($scriptDir));
        $fullUrl = $protocol . $host . $baseDir . '/' . $db_path;

        echo json_encode([
            "success" => true,
            "message" => "Uploaded successfully",
            "data" => [
                "document_url" => $fullUrl
            ]
        ]);
    } else {
        throw new Exception("File persistence error");
    }

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Upload failed"
    ]);
}
?>
