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
    // 2. Fetch Vehicle Info from delivery_profiles (Clean separation)
    $sql = "SELECT vehicle_type, vehicle_number, model_name, registration_year, insurance_expiry_date, vehicle_image FROM delivery_profiles WHERE user_id = ?";
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$user_id]);
    $vehicle = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$vehicle) {
        // Create entry if missing
        $pdo->prepare("INSERT IGNORE INTO delivery_profiles (user_id) VALUES (?)")->execute([$user_id]);
        $vehicle = [
            'vehicle_type' => '', 
            'vehicle_number' => '', 
            'model_name' => '', 
            'registration_year' => '', 
            'insurance_expiry_date' => null, 
            'vehicle_image' => ''
        ];
    }

    // Format Full URL for Vehicle Image (Dynamic)
    if (!empty($vehicle['vehicle_image'])) {
        $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
        $host = $_SERVER['HTTP_HOST'];
        $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
        $vehicle['vehicle_image'] = $protocol . $host . $scriptDir . '/' . ltrim($vehicle['vehicle_image'], '/');
    }

    echo json_encode([
        'success' => true,
        'data' => [
            'type' => $vehicle['vehicle_type'] ?? '',
            'model' => $vehicle['model_name'] ?? '',
            'number' => $vehicle['vehicle_number'] ?? '',
            'year' => $vehicle['registration_year'] ?? '',
            'insurance_expiry' => $vehicle['insurance_expiry_date'] ?? null,
            'vehicle_image' => $vehicle['vehicle_image'] ?? ''
        ]
    ]);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['success' => false, 'message' => 'DB Error', 'error' => $e->getMessage()]);
}
?>
