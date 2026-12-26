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
    // 2. Identify File Key
    $fileKey = isset($_FILES['vehicle_image']) ? 'vehicle_image' : (isset($_FILES['vehicleImage']) ? 'vehicleImage' : null);

    if (!$fileKey || $_FILES[$fileKey]['error'] !== UPLOAD_ERR_OK) {
        throw new Exception("No valid image file uploaded");
    }

    if ($_FILES[$fileKey]['size'] > 5 * 1024 * 1024) {
        throw new Exception("Image exceeds 5MB limit");
    }
    $finfo = finfo_open(FILEINFO_MIME_TYPE);
    $mime = finfo_file($finfo, $_FILES[$fileKey]['tmp_name']);
    finfo_close($finfo);
    $mimeMap = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];
    if (!isset($mimeMap[$mime])) {
        throw new Exception("Invalid image format. Only JPG, PNG, WEBP allowed");
    }

    // 3. Prep Directory
    $uploadDir = 'uploads/vehicles/';
    if (!is_dir($uploadDir)) {
        mkdir($uploadDir, 0755, true);
    }

    // 4. Clean existing image
    $stmt = $pdo->prepare("SELECT vehicle_image FROM delivery_profiles WHERE user_id = ?");
    $stmt->execute([$user_id]);
    $existingImg = $stmt->fetchColumn();

    if ($existingImg && file_exists($existingImg)) {
        @unlink($existingImg);
    }

    // 5. Save New Image
    $fileExt = $mimeMap[$mime];
    
    $fileName = "vehicle_" . $user_id . "_" . time() . "." . $fileExt;
    $targetPath = $uploadDir . $fileName;

    if (move_uploaded_file($_FILES[$fileKey]['tmp_name'], $targetPath)) {
        // Update Database
        $stmt = $pdo->prepare("UPDATE delivery_profiles SET vehicle_image = ? WHERE user_id = ?");
        $stmt->execute([$targetPath, $user_id]);

        // Generate URL
        $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
        $host = $_SERVER['HTTP_HOST'];
        $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
        $vehicle_image_url = $protocol . $host . $scriptDir . '/' . ltrim($targetPath, '/');

        echo json_encode([
            'success' => true,
            'message' => 'Vehicle image uploaded successfully',
            'data' => [
                'vehicle_image' => $vehicle_image_url
            ]
        ]);
    } else {
        throw new Exception("Failed to move uploaded file");
    }

} catch (Exception $e) {
    http_response_code(400);
    echo json_encode(['success' => false, 'message' => $e->getMessage()]);
}
?>
