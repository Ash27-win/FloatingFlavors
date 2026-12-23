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
    // 2. Fetch Profile details from users and delivery_profiles
    $sql = "
        SELECT 
            u.name,
            u.email,
            dp.phone,
            dp.profile_image,
            dp.rating,
            dp.tier,
            dp.emergency_contact
        FROM users u
        LEFT JOIN delivery_profiles dp ON u.id = dp.user_id
        WHERE u.id = ?
    ";
    
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$user_id]);
    $profile = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$profile) {
        http_response_code(404);
        echo json_encode(['status' => false, 'message' => 'Profile not found']);
        exit;
    }

    // 3. Format dynamic Full Image URL
    $imageUrl = null;
    if (!empty($profile['profile_image'])) {
        $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
        $host = $_SERVER['HTTP_HOST'];
        $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
        // Go 2 levels up as this is in api/delivery/ folder
        $baseDir = dirname(dirname($scriptDir));
        $imageUrl = $protocol . $host . $baseDir . '/' . ltrim($profile['profile_image'], '/');
    }

    // 4. Return Data in requested format
    echo json_encode([
        'status' => true,
        'message' => 'Profile fetched successfully',
        'data' => [
            'name' => $profile['name'] ?? '',
            'phone' => $profile['phone'] ?? '',
            'email' => $profile['email'] ?? '',
            'profile_image' => $imageUrl,
            'rating' => (float)($profile['rating'] ?? 5.0),
            'tier' => $profile['tier'] ?? 'Silver',
            'emergency_contact' => $profile['emergency_contact'] ?? ''
        ]
    ]);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['status' => false, 'message' => 'DB Error', 'error' => $e->getMessage()]);
}
?>
