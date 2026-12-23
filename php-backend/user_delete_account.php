<?php
require_once "config.php";
require_once "middleware.php";   // JWT required (was completely unauthenticated — anyone could delete any account)

$authRole = $GLOBALS['AUTH_ROLE'] ?? '';
$authUserId = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);

// Accept either form-encoded or JSON body (the app sends JSON).
$input = json_decode(file_get_contents('php://input'), true);
$user_id = $_POST['user_id'] ?? ($input['user_id'] ?? null);

// Non-admin users can only delete their own account.
if ($authRole !== 'Admin') {
    $user_id = $authUserId;
}

if (!$user_id) {
    http_response_code(400);
    echo json_encode([
        "success" => false,
        "message" => "User ID required"
    ]);
    exit;
}

$stmt = $pdo->prepare("DELETE FROM users WHERE id = ?");
$success = $stmt->execute([$user_id]);

echo json_encode([
    "success" => $success
]);
