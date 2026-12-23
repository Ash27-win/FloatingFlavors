<?php
require 'config.php';

function test_api($url, $method = 'GET', $postData = []) {
    echo "Testing $url ($method)...\n";
    
    // Mock the Authenticated User (ID 4 - Delivery Partner)
    // We'll set the environment to match what middleware expects
    $token = "MOCK_TOKEN"; // In real scenario, use a valid JWT
    
    // For local testing of logic, we can manually set the globals 
    // that middleware.php sets if we were calling it via HTTP.
    // However, since we are running via CLI, we'll simulate the DB effects.
    
    // Let's use a real delivery partner ID from the DB for testing
    global $pdo;
    $stmt = $pdo->query("SELECT id FROM users WHERE role = 'Delivery' LIMIT 1");
    $user = $stmt->fetch();
    if (!$user) {
        die("Error: No delivery partner found in users table for testing.\n");
    }
    $user_id = $user['id'];

    // We'll create a small wrapper to call the file directly and catch output
    ob_start();
    $_SERVER['REQUEST_METHOD'] = $method;
    if ($method === 'POST') {
        foreach ($postData as $key => $value) {
            $_POST[$key] = $value;
        }
    }
    
    // Define Auth Globals that middleware would usually provide
    $GLOBALS['AUTH_USER_ID'] = $user_id;
    $GLOBALS['AUTH_ROLE'] = 'Delivery';

    try {
        include $url;
    } catch (Exception $e) {
        echo "Execution Error: " . $e->getMessage() . "\n";
    }
    
    $output = ob_get_clean();
    echo "Response: $output\n\n";
    return json_decode($output, true);
}

echo "=== STARTING DELIVERY API TESTS ===\n\n";

// 1. Test Profile Fetch
$profile = test_api('api/delivery/profile.php', 'GET');

// 2. Test Profile Update
test_api('api/delivery/profile-update.php', 'POST', [
    'name' => 'Test Partner Updated',
    'emergency_contact' => '9876543210'
]);

// 3. Verify DB Update for Profile
$stmt = $pdo->prepare("SELECT name FROM users WHERE id = (SELECT user_id FROM delivery_profiles WHERE user_id = ?)");
// Wait, the previous update used $user_id. Let's check the users table directly.
$stmt = $pdo->prepare("SELECT u.name, dp.emergency_contact FROM users u JOIN delivery_profiles dp ON u.id = dp.user_id WHERE u.id = ?");
$stmt->execute([$GLOBALS['AUTH_USER_ID']]);
$db_user = $stmt->fetch();

if ($db_user && $db_user['name'] === 'Test Partner Updated' && $db_user['emergency_contact'] === '9876543210') {
    echo "✅ DB PERSISTENCE SUCCESS: Profile updated in database.\n\n";
} else {
    echo "❌ DB PERSISTENCE FAILED: Profile not found or not updated correctly.\n\n";
}

// 4. Test Vehicle Update
test_api('api/delivery/vehicle-update.php', 'POST', [
    'model_name' => 'Test Bike 2024',
    'vehicle_number' => 'TN-01-AB-1234'
]);

// 5. Verify DB Update for Vehicle
$stmt = $pdo->prepare("SELECT model_name FROM delivery_profiles WHERE user_id = ?");
$stmt->execute([$GLOBALS['AUTH_USER_ID']]);
$db_vehicle = $stmt->fetch();

if ($db_vehicle && $db_vehicle['model_name'] === 'Test Bike 2024') {
    echo "✅ DB PERSISTENCE SUCCESS: Vehicle updated in database.\n\n";
} else {
    echo "❌ DB PERSISTENCE FAILED: Vehicle not updated.\n\n";
}

echo "=== TESTS COMPLETE ===\n";
?>
