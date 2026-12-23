<?php
// test_analytics.php
$baseUrl = "http://localhost/floating_flavors_api";

function callApi($endpoint) {
    global $baseUrl;
    $url = $baseUrl . $endpoint;
    echo "\nTesting: $endpoint\n";
    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    // Add Admin Token header if needed, but for local test we might need to bypass or use a valid token.
    // Actually, the API checks for middleware auth.
    // We can simulate it by setting global vars in a wrapper or just use the existing test_env_setup.php logic?
    // Let's just run it via CLI with mocked globals if possible, OR just use the browser tool?
    // No, CLI is better. But `get_admin_analytics.php` includes `middleware.php`.
    // We can cheat by including the file directly in a wrapper that sets the globals.
    curl_close($ch);
}

// Better approach: Direct Include Wrapper
$_SERVER['REQUEST_METHOD'] = 'GET';
$_SERVER['HTTP_HOST'] = 'localhost';
$GLOBALS['AUTH_USER_ID'] = 1;
$GLOBALS['AUTH_ROLE'] = 'Admin';

echo "--- TEST 1: Weekly (Default) ---\n";
$_GET['period'] = 'week';
include 'get_admin_analytics.php';

echo "\n\n--- TEST 2: Monthly ---\n";
$_GET['period'] = 'month';
// reset output buffer if needed? 
// get_admin_analytics exits? No, I removed exit (checked code... wait).
// I did strict check: `if ($admin_id <= 0...) exit;`
// Code ends with echo json_encode... it implicitly ends.
// But if I include it twice, it might error on "cannot redeclare function".
// `get_admin_analytics.php` requires `middleware.php` which might be require_once.
// Let's try running it once via CLI query string.
?>
