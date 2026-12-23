<?php
error_reporting(E_ALL & ~E_WARNING & ~E_NOTICE); 
require_once 'config.php';

function test_api($file_basename, $method = 'GET', $postData = []) {
    echo "--- Testing: $file_basename ($method) ---\n";
    
    global $pdo;
    
    // 1. Find a Delivery user
    $stmt = $pdo->query("SELECT id FROM users WHERE role = 'Delivery' LIMIT 1");
    $user = $stmt->fetch();
    if (!$user) die("Error: No delivery partner found in users table.\n");
    $user_id = $user['id'];

    // 2. Setup Mock Environment
    $_POST = $postData;
    $_SERVER['REQUEST_METHOD'] = $method;
    $_SERVER['HTTP_HOST'] = 'localhost';
    $_SERVER['SCRIPT_NAME'] = '/api/delivery/' . $file_basename;
    
    $GLOBALS['AUTH_USER_ID'] = $user_id;
    $GLOBALS['AUTH_ROLE'] = 'Delivery';

    // 3. Execute
    // WE CHANGE DIRECTORY TO THE API FOLDER TO SOLVE PATH ISSUES
    $original_cwd = getcwd();
    chdir('C:/xampp/htdocs/floating_flavors_api/api/delivery');
    
    ob_start();
    try {
        include $file_basename;
    } catch (Exception $e) {
        echo "Error: " . $e->getMessage() . "\n";
    }
    $response = ob_get_clean();
    
    chdir($original_cwd); // Change back
    
    echo "Response: " . $response . "\n\n";
    return json_decode($response, true);
}

echo "=== DELIVERY API VERIFICATION ===\n\n";

// Test 1: Profile Fetch
test_api('profile.php', 'GET');

// Test 2: Profile Update
$updateData = [
    'name' => 'John Delivery',
    'email' => 'john.delivery@example.com',
    'emergency_contact' => '1234567890'
];
test_api('profile-update.php', 'POST', $updateData);

// Verify DB
$stmt = $pdo->prepare("SELECT u.name, u.email, dp.emergency_contact FROM users u JOIN delivery_profiles dp ON u.id = dp.user_id WHERE u.id = (SELECT id FROM users WHERE role = 'Delivery' LIMIT 1)");
$stmt->execute();
$row = $stmt->fetch();
if ($row['name'] == 'John Delivery' && $row['emergency_contact'] == '1234567890') {
    echo "✅ DB VERIFIED: Profile data stored successfully.\n\n";
} else {
    echo "❌ DB FAILED: Profile data mismatch.\n\n";
}

// Test 3: Vehicle Info
test_api('vehicle.php', 'GET');

// Test 4: Vehicle Update
test_api('vehicle-update.php', 'POST', [
    'model_name' => 'SpeedX 200',
    'vehicle_number' => 'DL-01-AB-1234'
]);

// Verify DB
$stmt = $pdo->prepare("SELECT model_name FROM delivery_profiles WHERE user_id = (SELECT id FROM users WHERE role = 'Delivery' LIMIT 1)");
$stmt->execute();
if ($stmt->fetch()['model_name'] == 'SpeedX 200') {
    echo "✅ DB VERIFIED: Vehicle data stored successfully.\n\n";
} else {
    echo "❌ DB FAILED: Vehicle data mismatch.\n\n";
}

echo "=== VERIFICATION COMPLETE ===\n";
?>
