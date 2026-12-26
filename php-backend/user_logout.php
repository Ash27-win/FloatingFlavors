<?php
require_once __DIR__ . "/config.php";
require_once __DIR__ . "/utils.php";

$input = json_decode(file_get_contents('php://input'), true);
if (!is_array($input)) $input = [];
$rt = trim((string)($input['refresh_token'] ?? ($_POST['refresh_token'] ?? '')));

try {
    if ($rt !== '') {
        $pdo->prepare("DELETE FROM refresh_tokens WHERE token = ?")->execute([$rt]);
    } else {
        $bearer = getBearerToken();
        if ($bearer) {
            $decoded = decode_jwt($bearer);
            $uid = isset($decoded['sub']) ? (int)$decoded['sub'] : 0;
            if ($uid > 0) {
                $pdo->prepare("DELETE FROM refresh_tokens WHERE user_id = ?")->execute([$uid]);
            }
        }
    }
} catch (Exception $e) {
    // Keep logout response clean; never leak token/DB details
}

echo json_encode([
    "success" => true,
    "message" => "Logged out successfully"
]);
