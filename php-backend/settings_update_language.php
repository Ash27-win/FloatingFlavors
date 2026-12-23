<?php
require_once "config.php";
require_once "middleware.php";   // JWT required (was unauthenticated — anyone could change anyone's settings)

// Accept JSON body (what the Android app sends) or classic form $_POST.
$input = json_decode(file_get_contents('php://input'), true);
if (!is_array($input)) $input = [];

// SECURITY: always act on the authenticated user (no client-supplied user_id).
$user_id = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);
$language = $_POST['language'] ?? ($input['language'] ?? null);

if ($user_id <= 0 || !$language) {
    http_response_code(400);
    echo json_encode([
        "success" => false,
        "message" => "Missing parameters"
    ]);
    exit;
}

// Whitelist: only known display languages are accepted.
$allowed = ["English", "Hindi"];
if (!in_array($language, $allowed, true)) {
    http_response_code(400);
    echo json_encode([
        "success" => false,
        "message" => "Unsupported language"
    ]);
    exit;
}

$stmt = $pdo->prepare("
    UPDATE users
    SET language = ?
    WHERE id = ?
");

$success = $stmt->execute([$language, $user_id]);

echo json_encode([
    "success" => $success
]);
