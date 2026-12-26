<?php
require_once __DIR__ . "/middleware.php";
requireRole(['Delivery', 'Admin']);
header("Content-Type: application/json");

$input = json_decode(file_get_contents("php://input"), true) ?: [];
$deliveryPartnerId = (int)($input['delivery_partner_id'] ?? ($GLOBALS['AUTH_USER_ID'] ?? 0));
if (($GLOBALS['AUTH_ROLE'] ?? '') === 'Delivery') {
    $deliveryPartnerId = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);
}

if ($deliveryPartnerId <= 0) {
    http_response_code(400);
    echo json_encode([
        "success" => false,
        "message" => "Delivery partner ID missing"
    ]);
    exit;
}

try {
    $stmt = $pdo->prepare("UPDATE delivery_partners SET is_online = 0 WHERE id = ?");
    $stmt->execute([$deliveryPartnerId]);

    if (!empty($input['refresh_token'])) {
        $pdo->prepare("DELETE FROM refresh_tokens WHERE token = ? AND user_id = ?")
            ->execute([$input['refresh_token'], $deliveryPartnerId]);
    }

    echo json_encode([
        "success" => true,
        "message" => "Delivery partner logged out successfully"
    ]);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Logout failed"
    ]);
}
