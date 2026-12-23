<?php
require_once "config.php";
require_once "middleware.php";   // JWT required (was unauthenticated — anyone could flip anyone's setting)

// Accept JSON body (what the Android app sends) or classic form $_POST.
$input = json_decode(file_get_contents('php://input'), true);
if (!is_array($input)) $input = [];

// SECURITY: always act on the authenticated user (no client-supplied user_id).
$user_id = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);
$enabled = $_POST['enabled'] ?? ($input['enabled'] ?? null);

if ($user_id <= 0 || $enabled === null) {
    http_response_code(400);
    echo json_encode([
        "success" => false,
        "message" => "Invalid request"
    ]);
    exit;
}

// Normalise to 0/1 so a JSON boolean false doesn't become an empty string.
$enabled = $enabled ? 1 : 0;

$stmt = $pdo->prepare("
    UPDATE users
    SET notifications_enabled = ?
    WHERE id = ?
");

$success = $stmt->execute([$enabled, $user_id]);

echo json_encode([
    "success" => $success
]);
