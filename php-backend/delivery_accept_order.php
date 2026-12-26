<?php
require_once __DIR__ . "/middleware.php";
requireRole(['Delivery', 'Admin']);
header("Content-Type: application/json");

$orderId = $_POST['order_id'] ?? null;
$deliveryId = $_POST['delivery_partner_id'] ?? null;
if (($GLOBALS['AUTH_ROLE'] ?? '') === 'Delivery') {
    $deliveryId = (int) ($GLOBALS['AUTH_USER_ID'] ?? 0);
}

if (!$orderId || !$deliveryId) {
    echo json_encode(["success"=>false,"message"=>"Missing params"]);
    exit;
}

$stmt = $pdo->prepare("
    UPDATE orders
    SET status = 'OUT_FOR_DELIVERY',
        delivery_partner_id = :dp
    WHERE id = :id
      AND (delivery_partner_id IS NULL OR delivery_partner_id = 0)
      AND status = 'CONFIRMED'
");

$stmt->execute([
    ':dp' => $deliveryId,
    ':id' => $orderId
]);


if ($stmt->rowCount() === 0) {
    echo json_encode(["success"=>false,"message"=>"Order already taken"]);
    exit;
}

    // ... (Existing WS logic) ...

    /* ================= 🔔 NOTIFICATION TRIGGER (NEW) ================= */
    require_once "send_notification_helper.php";
    
    // Notify User
    $uStmt = $pdo->prepare("SELECT user_id FROM orders WHERE id = ?");
    $uStmt->execute([$orderId]);
    $uRow = $uStmt->fetch(PDO::FETCH_ASSOC);

    if ($uRow) {
        try {
            sendNotification(
                $uRow['user_id'], 
                'User', 
                "Delivery Assigned 🚚",
                "A delivery partner has accepted your order #$orderId and is on the way to the restaurant.",
                "DELIVERY_ASSIGNED",
                $orderId,
                ['screen' => 'OrderTrackingScreen'] // Open map directly
            );
        } catch (Exception $e) {
            error_log("Failed to send push notification to user: " . $e->getMessage());
        }
    }
    /* ================================================================= */

    echo json_encode(["success"=>true, "message"=>"Order accepted"]);
