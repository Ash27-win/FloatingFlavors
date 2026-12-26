<?php
// get_live_location.php
require 'config.php';
require 'middleware.php';   // JWT required (was completely unauthenticated — live GPS of any order)
header("Content-Type: application/json");

// Prevent Caching
header("Cache-Control: no-cache, no-store, must-revalidate");
header("Pragma: no-cache"); 
header("Expires: 0");

$authRole = $GLOBALS['AUTH_ROLE'] ?? '';
$authUserId = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);

$order_id = $_GET['order_id'] ?? null;

if (!$order_id) {
    echo json_encode(["success" => false, "message" => "Missing order_id"]);
    exit;
}

try {
    // Fetch directly from orders + order_live_location (no nonexistent restaurants/o.updated_at columns)
    $sql = "
        SELECT 
            o.current_latitude, 
            o.current_longitude, 
            COALESCE(oll.updated_at, o.created_at) AS updated_at,
            o.status
        FROM orders o
        LEFT JOIN order_live_location oll ON oll.order_id = o.id
        WHERE o.id = :order_id
        ORDER BY oll.updated_at DESC
        LIMIT 1
    ";
    // Non-admin users may only poll their own orders.
    if ($authRole !== 'Admin') {
        $sql = str_replace("WHERE o.id = :order_id", "WHERE o.id = :order_id AND o.user_id = :uid", $sql);
    }
    $stmt = $pdo->prepare($sql);
    $params = ['order_id' => $order_id];
    if ($authRole !== 'Admin') {
        $params['uid'] = $authUserId;
    }
    $stmt->execute($params);
    $order = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$order) {
        echo json_encode(["success" => false, "message" => "Order not found"]);
        exit;
    }

    // A) Live Driver Location
    if (!empty($order['current_latitude']) && !empty($order['current_longitude']) && (float)$order['current_latitude'] != 0.0) {
        echo json_encode([
            "success" => true,
            "source" => "live_driver",
            "location" => [
                "latitude" => (float)$order['current_latitude'],
                "longitude" => (float)$order['current_longitude'],
                "updated_at" => $order['updated_at']
            ]
        ]);
        exit;
    }

    // B) Restaurant Fallback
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

    // C) Waiting
    echo json_encode([
        "success" => false, 
        "message" => "Location waiting for update..."
    ]);

} catch (Exception $e) {
    echo json_encode(["success" => false, "message" => "DB Error: " . $e->getMessage()]);
}
?>
