<?php
require_once "middleware.php"; // Auth

// 1. Verify Role
$user_id = $GLOBALS['AUTH_USER_ID'] ?? 0;
$role = $GLOBALS['AUTH_ROLE'] ?? '';

if ($user_id <= 0 || $role !== 'Delivery') {
    http_response_code(403);
    echo json_encode(['success' => false, 'message' => 'Delivery Partner access only']);
    exit;
}

try {
    $name = $_POST['name'] ?? null;
    $email = $_POST['email'] ?? null;
    $phone = $_POST['phone'] ?? null;
    $emergency_contact = $_POST['emergency_contact'] ?? null;
    
    $pdo->beginTransaction();

    // 2. Update User Table (Name/Email)
    // Check strict null vs empty to allow clearing fields if needed (though name/email shouldn't be empty)
    if ($name !== null || $email !== null) {
        $fields = [];
        $params = [];
        if ($name !== null && trim($name) !== '') { $fields[] = "name = ?"; $params[] = trim($name); }
        if ($email !== null && trim($email) !== '') { $fields[] = "email = ?"; $params[] = trim($email); }
        
        if (!empty($fields)) {
            $params[] = $user_id;
            $sql = "UPDATE users SET " . implode(", ", $fields) . " WHERE id = ?";
            $stmt = $pdo->prepare($sql);
            $stmt->execute($params);
        }
    }

    // 3. Update Delivery Profile (Phone/Emergency Contact)
    $profileFields = [];
    $profileParams = [];

    if ($phone !== null) { $profileFields[] = "phone = ?"; $profileParams[] = trim($phone); }
    if ($emergency_contact !== null) { $profileFields[] = "emergency_contact = ?"; $profileParams[] = trim($emergency_contact); }

    if (!empty($profileFields)) {
        $profileParams[] = $user_id;
        $stmt = $pdo->prepare("UPDATE delivery_profiles SET " . implode(", ", $profileFields) . " WHERE user_id = ?");
        $stmt->execute($profileParams);
    }

    // 4. Handle Image Upload
    $profile_image_path = null;
    if (isset($_FILES['profile_image']) && $_FILES['profile_image']['error'] === UPLOAD_ERR_OK) {
        // --- ADDED: Delete Old File Logic ---
        $stmt_check = $pdo->prepare("SELECT profile_image FROM delivery_profiles WHERE user_id = ?");
        $stmt_check->execute([$user_id]);
        $old_image = $stmt_check->fetchColumn();
        
        if ($old_image && file_exists($old_image)) {
            unlink($old_image); // Physical delete of old photo
        }
        // -------------------------------------

        $uploadDir = 'uploads/profiles/';
        if (!is_dir($uploadDir)) {
            mkdir($uploadDir, 0755, true);
        }

        $finfo = finfo_open(FILEINFO_MIME_TYPE);
        $mime = finfo_file($finfo, $_FILES['profile_image']['tmp_name']);
        finfo_close($finfo);
        $mimeMap = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];
        
        if (isset($mimeMap[$mime]) && $_FILES['profile_image']['size'] <= 5 * 1024 * 1024) {
            $fileExt = $mimeMap[$mime];
            // Unique Name for session: delivery_UserID_Timestamp.ext
            $fileName = "delivery_" . $user_id . "_" . time() . "." . $fileExt;
            $targetPath = $uploadDir . $fileName;

            if (move_uploaded_file($_FILES['profile_image']['tmp_name'], $targetPath)) {
                $profile_image_path = $targetPath;
                // Update DB
                $stmt = $pdo->prepare("UPDATE delivery_profiles SET profile_image = ? WHERE user_id = ?");
                $stmt->execute([$profile_image_path, $user_id]);
            } else {
                throw new Exception("Failed to upload image");
            }
        } else {
             throw new Exception("Invalid file type. Allowed: jpg, jpeg, png, webp");
        }
    }

    $pdo->commit();

    echo json_encode([
        'success' => true, 
        'message' => 'Profile updated successfully',
        'image_url' => $profile_image_path ? ((!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off' ? "https://" : "http://") . $_SERVER['HTTP_HOST'] . str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])) . '/' . ltrim($profile_image_path, '/')) : null
    ]);

} catch (Exception $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    http_response_code(500);
    echo json_encode(['success' => false, 'message' => 'Update failed', 'error' => $e->getMessage()]);
}
?>
