<?php
require_once 'config.php';

// --- CONFIG ---
$TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOjQsInJvbGUiOiJEZWxpdmVyeSIsImlhdCI6MTc3NTMxOTUwMCwiZXhwIjoxNzc1MzIzMTAwfQ.k-9_6Q8ZGq_ZuLLubD6thhBCqAtc58MmwIDxTm93cPE";
$BASE_URL = "http://localhost/floating_flavors_api/";

function call_api($endpoint, $method = 'GET', $data = []) {
    global $TOKEN, $BASE_URL;
    $url = $BASE_URL . $endpoint;
    
    echo "Testing: $url ($method)...\n";
    
    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, [
        "Authorization: Bearer $TOKEN",
        "Content-Type: application/x-www-form-urlencoded"
    ]);

    if ($method === 'POST') {
        curl_setopt($ch, CURLOPT_POST, true);
        curl_setopt($ch, CURLOPT_POSTFIELDS, http_build_query($data));
    }

    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);

    echo "HTTP Status: $httpCode\n";
    echo "Response: $response\n\n";
    
    return json_decode($response, true);
}

echo "=== STARTING DELIVERY API VERIFICATION ===\n\n";

// 1. Partner Profile Screen
call_api('api/delivery/profile.php');

// 2. Edit Profile Screen (Update Name & Emergency Contact)
$ts = time();
call_api('api/delivery/profile-update.php', 'POST', [
    'name' => 'John Delivery Master ' . $ts,
    'emergency_contact' => '1234567890'
]);

// 3. Verify DB for Profile Update
global $pdo;
$stmt = $pdo->prepare("SELECT u.name, dp.emergency_contact FROM users u JOIN delivery_profiles dp ON u.id = dp.user_id WHERE u.id = 4");
$stmt->execute();
$row = $stmt->fetch();
if ($row && strpos($row['name'], 'John Delivery Master') !== false && $row['emergency_contact'] === '1234567890') {
    echo "✅ DB SUCCESS: Profile updated correctly.\n\n";
} else {
    echo "❌ DB FAILED: Profile update not persisted.\n\n";
}

// 4. Vehicle Information Screen
call_api('api/delivery/vehicle.php');

// 5. Update Vehicle Information
call_api('api/delivery/vehicle-update.php', 'POST', [
    'model_name' => 'Swift X ' . date('Y'),
    'vehicle_number' => 'TN-01-XX-9999'
]);

// 6. Verify DB for Vehicle Update
$stmt = $pdo->prepare("SELECT model_name, vehicle_number FROM delivery_profiles WHERE user_id = 4");
$stmt->execute();
$row = $stmt->fetch();
if ($row && strpos($row['model_name'], 'Swift X') !== false && $row['vehicle_number'] === 'TN-01-XX-9999') {
    echo "✅ DB SUCCESS: Vehicle info updated correctly.\n\n";
} else {
    echo "❌ DB FAILED: Vehicle info update not persisted.\n\n";
}

// 7. Documents Screen
call_api('api/delivery/documents.php');

echo "=== VERIFICATION COMPLETE ===\n";
?>
