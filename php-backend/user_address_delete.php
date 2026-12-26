<?php
require_once __DIR__ . "/middleware.php";

$id = $_POST['address_id'] ?? null;
if (!$id) {
    http_response_code(400);
    echo json_encode(["success" => false, "message" => "address_id required"]);
    exit;
}

if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User') {
    $stmt = $pdo->prepare("DELETE FROM user_addresses WHERE id=? AND user_id=?");
    $stmt->execute([$id, (int) ($GLOBALS['AUTH_USER_ID'] ?? 0)]);
    if ($stmt->rowCount() === 0) {
        http_response_code(403);
        echo json_encode(["success" => false, "message" => "Address not found or forbidden"]);
        exit;
    }
} else {
    $stmt = $pdo->prepare("DELETE FROM user_addresses WHERE id=?");
    $stmt->execute([$id]);
}

echo json_encode(["success"=>true]);
