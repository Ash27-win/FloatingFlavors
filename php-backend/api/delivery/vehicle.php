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
    // 2. Fetch Vehicle Info from delivery_profiles
    $sql = "SELECT vehicle_type, vehicle_number, model_name, registration_year, insurance_expiry_date FROM delivery_profiles WHERE user_id = ?";
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$user_id]);
    $vehicle = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$vehicle) {
        $vehicle = ['vehicle_type' => '', 'vehicle_number' => '', 'model_name' => '', 'registration_year' => '', 'insurance_expiry_date' => null];
    }

    $insurance_status = 'Expired';
    if (!empty($vehicle['insurance_expiry_date'])) {
        $today = date('Y-m-d');
        if ($vehicle['insurance_expiry_date'] >= $today) {
            $insurance_status = 'Active';
        }
    }

    echo json_encode([
        'status' => true,
        'message' => 'Vehicle information fetched successfully',
        'data' => [
            'vehicle_type' => $vehicle['vehicle_type'] ?? '',
            'model_name' => $vehicle['model_name'] ?? '',
            'vehicle_number' => $vehicle['vehicle_number'] ?? '',
            'registration_year' => $vehicle['registration_year'] ?? '',
            'insurance_expiry_date' => $vehicle['insurance_expiry_date'] ?? null,
            'insurance_status' => $insurance_status
        ]
    ]);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['status' => false, 'message' => 'DB Error', 'error' => $e->getMessage()]);
}
?>
