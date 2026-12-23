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
    // 2. Fetch/Update Logic
    $type = $_POST['vehicle_type'] ?? null;
    $model = $_POST['model_name'] ?? null;
    $number = $_POST['vehicle_number'] ?? null;
    $year = $_POST['registration_year'] ?? null;
    $insurance_expiry = $_POST['insurance_expiry_date'] ?? null;

    $fields = [];
    $params = [];
    
    if ($type !== null) { $fields[] = "vehicle_type = ?"; $params[] = trim($type); }
    if ($model !== null) { $fields[] = "model_name = ?"; $params[] = trim($model); }
    if ($number !== null) { $fields[] = "vehicle_number = ?"; $params[] = trim($number); }
    if ($year !== null) { $fields[] = "registration_year = ?"; $params[] = trim($year); }
    if ($insurance_expiry !== null && $insurance_expiry !== '') { $fields[] = "insurance_expiry_date = ?"; $params[] = trim($insurance_expiry); }
    
    if (!empty($fields)) {
        $params[] = $user_id;
        $sql = "UPDATE delivery_profiles SET " . implode(", ", $fields) . " WHERE user_id = ?";
        $stmt = $pdo->prepare($sql);
        $stmt->execute($params);
        
        echo json_encode([
            'status' => true, 
            'message' => 'Vehicle information updated successfully',
            'data' => []
        ]);
    } else {
        echo json_encode([
            'status' => true, 
            'message' => 'No changes provided',
            'data' => []
        ]);
    }

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['status' => false, 'message' => 'Update failed', 'error' => $e->getMessage()]);
}
?>
