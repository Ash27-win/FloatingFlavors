<?php
require_once "../../middleware.php"; // Auth
header("Content-Type: application/json");

// 1. Verify Role
$user_id = $GLOBALS['AUTH_USER_ID'] ?? 0;
$role = $GLOBALS['AUTH_ROLE'] ?? '';

if ($user_id <= 0 || $role !== 'Delivery') {
    http_response_code(403);
    echo json_encode(['status' => false, 'message' => 'Delivery Partner access only']);
    exit;
}

try {
    // 2. Fetch input parameters
    $name = $_POST['name'] ?? null;
    $email = $_POST['email'] ?? null;
    $emergency_contact = $_POST['emergency_contact'] ?? null;
    
    $pdo->beginTransaction();

    // 3. Update User Table (Name/Email)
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

    // 4. Update Delivery Profile (Emergency Contact)
    if ($emergency_contact !== null) {
        $stmt = $pdo->prepare("UPDATE delivery_profiles SET emergency_contact = ? WHERE user_id = ?");
        $stmt->execute([trim($emergency_contact), $user_id]);
    }

    // 5. Handle Image Upload (Optional)
    $profile_image_url = null;
    if (isset($_FILES['profile_image']) && $_FILES['profile_image']['error'] === UPLOAD_ERR_OK) {
        $target_dir = "../../uploads/profiles/";
        if (!is_dir($target_dir)) {
            mkdir($target_dir, 0755, true);
        }

        $file_extension = strtolower(pathinfo($_FILES['profile_image']['name'], PATHINFO_EXTENSION));
        $new_filename = "delivery_profile_" . $user_id . "_" . time() . "." . $file_extension;
        $target_file = $target_dir . $new_filename;

        if (move_uploaded_file($_FILES['profile_image']['tmp_name'], $target_file)) {
            $db_path = "uploads/profiles/" . $new_filename;
            $stmt = $pdo->prepare("UPDATE delivery_profiles SET profile_image = ? WHERE user_id = ?");
            $stmt->execute([$db_path, $user_id]);

            // Form dynamic Full URL
            $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
            $host = $_SERVER['HTTP_HOST'];
            $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
            $baseDir = dirname(dirname($scriptDir));
            $profile_image_url = $protocol . $host . $baseDir . '/' . $db_path;
        } else {
             throw new Exception("Profile image upload failed");
        }
    }

    $pdo->commit();

    echo json_encode([
        'status' => true,
        'message' => 'Profile updated successfully',
        'data' => [
            'profile_image' => $profile_image_url
        ]
    ]);

} catch (Exception $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    http_response_code(500);
    echo json_encode(['status' => false, 'message' => 'Update failed', 'error' => $e->getMessage()]);
}
?>
