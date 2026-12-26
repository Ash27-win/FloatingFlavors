<?php
require_once __DIR__ . "/middleware.php";

$cart_item_id = $_POST['cart_item_id'] ?? null;

if (!$cart_item_id) {
    echo json_encode(["success"=>false,"message"=>"Missing id"]);
    exit;
}

if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User') {
    $ownStmt = $pdo->prepare('SELECT c.user_id FROM cart_items ci JOIN cart c ON c.id = ci.cart_id WHERE ci.id = ?');
    $ownStmt->execute([$cart_item_id]);
    $own = $ownStmt->fetch(PDO::FETCH_ASSOC);
    if ($own && (int) $own['user_id'] !== (int) ($GLOBALS['AUTH_USER_ID'] ?? 0)) {
        http_response_code(403);
        echo json_encode(["success" => false, "message" => "Forbidden"]);
        exit;
    }
}

$pdo->prepare("DELETE FROM cart_items WHERE id=?")->execute([$cart_item_id]);

echo json_encode(["success"=>true,"message"=>"Item removed"]);
