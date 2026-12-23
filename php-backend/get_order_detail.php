<?php
// get_order_detail.php
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/middleware.php';
require_once __DIR__ . '/order_payment_helpers.php';

try {
    $authRole = $GLOBALS['AUTH_ROLE'] ?? '';
    $authUserId = (int) ($GLOBALS['AUTH_USER_ID'] ?? 0);
    $canViewAll = in_array($authRole, ['Admin', 'Delivery'], true);

    // GET param ?id=123 or body JSON with {"id":123}
    $id = $_GET['id'] ?? null;
    if (!$id) {
        $input = json_decode(file_get_contents('php://input'), true);
        $id = $input['id'] ?? null;
    }

    if (!$id || !ctype_digit((string) $id)) {
        http_response_code(400);
        echo json_encode([
            'status' => false,
            'success' => false,
            'message' => 'id required',
            'data' => null
        ]);
        exit;
    }
    $orderId = (int) $id;

    $sql = "
        SELECT
            o.*,
            CONCAT_WS(', ',
                NULLIF(ua.house, ''),
                NULLIF(ua.area, ''),
                NULLIF(ua.city, ''),
                NULLIF(CONCAT(
                    COALESCE(ua.pincode, ''),
                    IF(ua.landmark IS NOT NULL AND ua.landmark != '', CONCAT(' (', ua.landmark, ')'), '')
                ), '')
            ) AS delivery_address,
            COALESCE(up.phone, '') AS customer_phone
        FROM orders o
        LEFT JOIN user_addresses ua ON ua.id = o.user_address_id
        LEFT JOIN user_profiles up ON up.user_id = o.user_id
        WHERE o.id = :id
    ";

    // Regular users may only read their own orders; Admin & Delivery may read order details.
    if (!$canViewAll) {
        $sql .= ' AND o.user_id = :uid';
    }

    $stmt = $pdo->prepare($sql);
    $params = [':id' => $orderId];
    if (!$canViewAll) {
        $params[':uid'] = $authUserId;
    }
    $stmt->execute($params);
    $order = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$order) {
        http_response_code(404);
        echo json_encode([
            'status' => false,
            'success' => false,
            'message' => 'Order not found',
            'data' => null
        ]);
        exit;
    }

    // Fetch items
    $itemStmt = $pdo->prepare('SELECT name, qty FROM order_items WHERE order_id = :oid');
    $itemStmt->execute([':oid' => $orderId]);
    $items = $itemStmt->fetchAll(PDO::FETCH_ASSOC);

    $itemList = array_map(static function ($it) {
        return [
            'name' => (string) ($it['name'] ?? ''),
            'qty' => (int) ($it['qty'] ?? 0)
        ];
    }, $items);

    $ts = formatOrderTimestamps($order['created_at'] ?? null);
    $paymentInfo = getOrderPaymentInfo($pdo, $orderId, $order);

    $resp = [
        'status' => true,
        'success' => true,
        'message' => 'Order fetched',
        'data' => [
            'id' => (string) $order['id'],
            'customer_name' => (string) ($order['customer_name'] ?? ''),
            'items' => $itemList,
            'status' => (string) ($order['status'] ?? ''),
            'reject_reason' => (string) ($order['reject_reason'] ?? ''),
            'created_at' => $ts['created_at'],
            'time_ago' => $ts['time_ago'],
            'distance' => (string) ($order['distance'] ?? ''),
            'amount' => (string) ($order['amount'] ?? '0'),
            'delivery_partner_id' => (string) ($order['delivery_partner_id'] ?? ''),
            'delivery_address' => (string) ($order['delivery_address'] ?? ''),
            'customer_phone' => (string) ($order['customer_phone'] ?? ''),
            'payment_method' => $paymentInfo['payment_method'],
            'txn_id' => $paymentInfo['txn_id'],
        ]
    ];

    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($resp, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'status' => false,
        'success' => false,
        'message' => 'Server error',
        'error' => $e->getMessage(),
        'data' => null
    ]);
}
