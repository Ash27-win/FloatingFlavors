<?php
require_once "config.php";

// MOCK AUTH
$user_id = 4;
$role = 'Delivery';

header("Content-Type: application/json");

try {
    // 2. Fetch Profile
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
            dp.total_deliveries,
            dp.is_verified,
            dp.joined_at
        FROM users u
        LEFT JOIN delivery_profiles dp ON u.id = dp.user_id
        WHERE u.id = ?
    ";
    
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$user_id]);
    $profile = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$profile) {
        echo json_encode(['success' => false, 'message' => 'Profile not found']);
        exit;
    }

    // 3. Format Image URL
    if (!empty($profile['profile_image'])) {
         // Hack for CLI test: use localhost
         $profile['profile_image'] = "http://localhost/floating_flavors_api/" . $profile['profile_image'];
    }

    // 4. Return Data
    echo json_encode([
        'success' => true,
        'profile' => [
            'name' => $profile['name'],
            'email' => $profile['email'],
            'phone' => $profile['phone'] ?? '',
            'profile_image' => $profile['profile_image'] ?? '',
            'rating' => (float)($profile['rating'] ?? 5.0),
            'tier' => $profile['tier'] ?? 'Silver',
            'vehicle' => [
                'type' => $profile['vehicle_type'] ?? '',
                'number' => $profile['vehicle_number'] ?? ''
            ],
            'stats' => [
                'total_deliveries' => (int)($profile['total_deliveries'] ?? 0),
                'joined_at' => $profile['joined_at']
            ],
            'is_verified' => (bool)$profile['is_verified']
        ]
    ], JSON_PRETTY_PRINT);

} catch (PDOException $e) {
    echo json_encode(['success' => false, 'message' => 'DB Error', 'error' => $e->getMessage()]);
}
?>
