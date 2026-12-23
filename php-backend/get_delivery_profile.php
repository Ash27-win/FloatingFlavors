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
    // 2. Fetch Profile & Real Stats
    // We calculate total_deliveries from the REAL orders table for accuracy.
    $sql = "
        SELECT 
            u.name,
            u.email,
            dp.phone,
            dp.profile_image,
            dp.vehicle_type,
            dp.vehicle_number,
            dp.rating,
            dp.tier,
            dp.is_verified,
            dp.joined_at,
            dp.emergency_contact,
            (SELECT COUNT(*) FROM orders WHERE delivery_partner_id = u.id AND status IN ('DELIVERED','COMPLETED')) as real_delivery_count
        FROM users u
        LEFT JOIN delivery_profiles dp ON u.id = dp.user_id
        WHERE u.id = ?
    ";
    
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$user_id]);
    $profile = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$profile) {
        http_response_code(404);
        echo json_encode(['success' => false, 'message' => 'Profile not found']);
        exit;
    }

    // 3. Format Image URL (Dynamic - Safe for any folder name)
    if (!empty($profile['profile_image'])) {
        $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
        $host = $_SERVER['HTTP_HOST'];
        $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
        // Remove leading slash from db path if present to avoid double slash, dependent on storage
        $cleanPath = ltrim($profile['profile_image'], '/');
        $profile['profile_image'] = $protocol . $host . $scriptDir . '/' . $cleanPath;
    }

    // 4. Return Data
    echo json_encode([
        'success' => true,
        'profile' => [
            'name' => $profile['name'],
            'email' => $profile['email'],
            'phone' => $profile['phone'] ?? '',
            'emergency_contact' => $profile['emergency_contact'] ?? '',
            'profile_image' => $profile['profile_image'] ?? '',
            'rating' => (float)($profile['rating'] ?? 5.0),
            'tier' => $profile['tier'] ?? 'Silver',
            'vehicle' => [
                'type' => $profile['vehicle_type'] ?? '',
                'number' => $profile['vehicle_number'] ?? ''
            ],
            'stats' => [
                'total_deliveries' => (int)($profile['real_delivery_count'] ?? 0),
                'joined_at' => $profile['joined_at']
            ],
            'is_verified' => (bool)$profile['is_verified'],
            'is_pro' => (float)($profile['rating'] ?? 0) >= 4.5
        ]
    ]);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['success' => false, 'message' => 'DB Error', 'error' => $e->getMessage()]);
}
?>
