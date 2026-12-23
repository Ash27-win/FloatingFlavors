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
    // 2. Handle both JSON and Multipart
    $jsonData = json_decode(file_get_contents("php://input"), true);
    
    $type = $jsonData['vehicle_type'] ?? $_POST['vehicle_type'] ?? null;
    $model = $jsonData['model_name'] ?? $_POST['model_name'] ?? null;
    $number = $jsonData['vehicle_number'] ?? $_POST['vehicle_number'] ?? null;
    $year = $jsonData['registration_year'] ?? $_POST['registration_year'] ?? null;
    $insurance_expiry = $jsonData['insurance_expiry_date'] ?? $_POST['insurance_expiry_date'] ?? null;

    $fields = [];
    $params = [];
    
    if ($type !== null) { $fields[] = "vehicle_type = ?"; $params[] = trim($type); }
    if ($model !== null) { $fields[] = "model_name = ?"; $params[] = trim($model); }
    if ($number !== null) { $fields[] = "vehicle_number = ?"; $params[] = trim($number); }
    if ($year !== null) { $fields[] = "registration_year = ?"; $params[] = trim($year); }
    
    // Normalize Date format for MySQL (YYYY-MM-DD)
    if ($insurance_expiry !== null && $insurance_expiry !== '') { 
    $clean = str_replace('Expires: ', '', $insurance_expiry);
    $dateObj = DateTime::createFromFormat('d M Y', $clean);

    if ($dateObj) {
        $formatted_date = $dateObj->format('Y-m-d');
        $fields[] = "insurance_expiry_date = ?"; 
        $params[] = $formatted_date; 
    }
}

    // 3. Handle Vehicle Image Upload (Dedicated column: vehicle_image)
    $vehicle_image_url = null;
    $fileKey = isset($_FILES['vehicle_image']) ? 'vehicle_image' : (isset($_FILES['vehicleImage']) ? 'vehicleImage' : null);
    
    if ($fileKey && $_FILES[$fileKey]['error'] === UPLOAD_ERR_OK) {
        
        // Strict Backend Validation
        $size = $_FILES[$fileKey]['size'];
        if ($size > 5 * 1024 * 1024) {
            http_response_code(400);
            echo json_encode(['success' => false, 'message' => 'Image exceeds 5MB limit.']);
            exit;
        }

        $finfo = finfo_open(FILEINFO_MIME_TYPE);
        $mime = finfo_file($finfo, $_FILES[$fileKey]['tmp_name']);
        finfo_close($finfo);
        
        $allowed_mimes = ['image/jpeg', 'image/png', 'image/webp'];
        if (!in_array($mime, $allowed_mimes)) {
            http_response_code(400);
            echo json_encode(['success' => false, 'message' => 'Invalid file format. Allowed: JPG, PNG, WEBP.']);
            exit;
        }

        // Fetch existing image to delete (STRICT: only vehicle_image)
        $stmt = $pdo->prepare("SELECT vehicle_image FROM delivery_profiles WHERE user_id = ?");
        $stmt->execute([$user_id]);
        $existingImg = $stmt->fetchColumn();

        if ($existingImg && file_exists($existingImg)) {
            unlink($existingImg); 
        }

        $uploadDir = 'uploads/vehicles/';
        if (!is_dir($uploadDir)) {
            mkdir($uploadDir, 0755, true);
        }

        $fileExt = strtolower(pathinfo($_FILES[$fileKey]['name'], PATHINFO_EXTENSION));
        if (empty($fileExt)) {
            $mime = $_FILES[$fileKey]['type'];
            if (strpos($mime, 'pdf') !== false) $fileExt = 'pdf';
            else $fileExt = 'jpg';
        }

        // Unique filename to prevent cache issues
        $fileName = "vehicle_" . $user_id . "_" . time() . "." . $fileExt;
        $targetPath = $uploadDir . $fileName;

        if (move_uploaded_file($_FILES[$fileKey]['tmp_name'], $targetPath)) {
            $fields[] = "vehicle_image = ?";
            $params[] = $targetPath;

            $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
            $host = $_SERVER['HTTP_HOST'];
            $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
            $vehicle_image_url = $protocol . $host . $scriptDir . '/' . ltrim($targetPath, '/');
        }
    }
    
    if (!empty($fields)) {
        $params[] = $user_id;
        $sql = "UPDATE delivery_profiles SET " . implode(", ", $fields) . " WHERE user_id = ?";
        $stmt = $pdo->prepare($sql);
        $stmt->execute($params);
        
        echo json_encode([
            'success' => true, 
            'message' => 'Vehicle information updated successfully',
            'data' => [
                'vehicle_image' => $vehicle_image_url
            ]
        ]);
    } else {
        echo json_encode(['success' => true, 'message' => 'No changes provided']);
    }

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['success' => false, 'message' => 'Update failed', 'error' => $e->getMessage()]);
}
?>
