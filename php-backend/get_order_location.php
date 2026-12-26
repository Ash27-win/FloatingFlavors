<?php
require_once __DIR__ . '/middleware.php';
header("Content-Type: application/json");
// 🔥 Prevent Caching (Crucial for Real-Time Tracking)
header("Cache-Control: no-cache, no-store, must-revalidate");
header("Pragma: no-cache");
header("Expires: 0");
$order_id = $_GET['order_id'] ?? null;
if (!$order_id) {
    echo json_encode(["success" => false, "message" => "Missing order_id"]);
    exit;
}
try {
    $authRole = $GLOBALS['AUTH_ROLE'] ?? '';
    $authUserId = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);

    $sql = "
        SELECT 
            o.current_latitude, 
            o.current_longitude, 
            COALESCE(oll.updated_at, o.created_at) AS updated_at,
            o.status
        FROM orders o
        LEFT JOIN order_live_location oll ON oll.order_id = o.id
        WHERE o.id = :order_id
    ";
    $params = ['order_id' => $order_id];
    if ($authRole === 'User') {
        $sql .= " AND o.user_id = :uid";
        $params['uid'] = $authUserId;
    }
    $sql .= " ORDER BY oll.updated_at DESC LIMIT 1";

    $stmt = $pdo->prepare($sql);
    $stmt->execute($params);
    $order = $stmt->fetch(PDO::FETCH_ASSOC);
    if (!$order) {
        echo json_encode(["success" => false, "message" => "Order not found"]);
        exit;
    }
    // A) Check if we have a LIVE Driver Location
    // We check if it's not null and not 0.0
    if (!empty($order['current_latitude']) && !empty($order['current_longitude']) && (float)$order['current_latitude'] != 0.0) {
        echo json_encode([
            "success" => true,
            "source" => "live_driver", // Debug flag
            "location" => [
                "latitude" => (float)$order['current_latitude'],
                "longitude" => (float)$order['current_longitude'],
                "updated_at" => $order['updated_at']
            ]
        ]);
        exit;
    }
    // B) Fallback: If Driver hasn't moved yet, show RESTAURANT Location
    // (Your existing logic, tailored for accuracy)
    if (!empty($order['rest_lat']) && !empty($order['rest_lng'])) {
        echo json_encode([
            "success" => true,
            "source" => "restaurant_fallback",
            "location" => [
                "latitude" => (float)$order['rest_lat'],
                "longitude" => (float)$order['rest_lng'],
                "updated_at" => date('Y-m-d H:i:s')
            ]
        ]);
        exit;
    }
    // C) No Data Available
    echo json_encode([
        "success" => false, 
        "message" => "Location waiting for update..."
    ]);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["success" => false, "message" => "Failed to load location"]);
}
?>