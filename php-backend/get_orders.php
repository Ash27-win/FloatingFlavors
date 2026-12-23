<?php
// get_orders.php
require_once __DIR__ . '/middleware.php';
require_once __DIR__ . '/order_payment_helpers.php';

try {
    $authUserId = (int) ($GLOBALS['AUTH_USER_ID'] ?? 0);
    $authRole = (string) ($GLOBALS['AUTH_ROLE'] ?? '');
    $requestedUserId = isset($_GET['user_id']) && ctype_digit((string) $_GET['user_id'])
        ? (int) $_GET['user_id']
        : null;

    $whereSql = '';
    $params = [];

    if ($authRole === 'User') {
        $whereSql = 'WHERE o.user_id = :uid';
        $params[':uid'] = $authUserId;
    } elseif ($requestedUserId !== null && $requestedUserId > 0) {
        $whereSql = 'WHERE o.user_id = :uid';
        $params[':uid'] = $requestedUserId;
    }

    $stmt = $pdo->prepare("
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
        $whereSql
        ORDER BY o.id DESC
    ");
    $stmt->execute($params);
    $orders = $stmt->fetchAll(PDO::FETCH_ASSOC);

    $result = [];

    foreach ($orders as $row) {
        $orderId = (int) $row['id'];

        $itemStmt = $pdo->prepare('SELECT name, qty FROM order_items WHERE order_id = :oid');
        $itemStmt->execute(['oid' => $orderId]);
        $items = $itemStmt->fetchAll(PDO::FETCH_ASSOC);

        $normalizedItems = array_map(static function ($it) {
            return [
                'name' => (string) ($it['name'] ?? ''),
                'qty' => (int) ($it['qty'] ?? 0)
            ];
        }, $items);

        $ts = formatOrderTimestamps($row['created_at'] ?? null);
        $timeAgo = !empty($row['created_at']) ? $ts['time_ago'] : (string) ($row['time_ago'] ?? 'just now');
        $paymentInfo = getOrderPaymentInfo($pdo, $orderId, $row);

        $result[] = [
            'id' => (string) $row['id'],
            'customer_name' => (string) ($row['customer_name'] ?? ''),
            'items' => $normalizedItems,
            'status' => (string) ($row['status'] ?? ''),
            'created_at' => !empty($row['created_at']) ? $ts['created_at'] : null,
            'time_ago' => $timeAgo,
            'distance' => (string) ($row['distance'] ?? ''),
            'amount' => (string) ($row['amount'] ?? '0'),
            'delivery_partner_id' => $row['delivery_partner_id'] !== null ? (string) $row['delivery_partner_id'] : null,
            'delivery_address' => (string) ($row['delivery_address'] ?? ''),
            'customer_phone' => (string) ($row['customer_phone'] ?? ''),
            'payment_method' => $paymentInfo['payment_method'],
            'txn_id' => $paymentInfo['txn_id'],
        ];
    }

    echo json_encode([
        'status' => true,
        'success' => true,
        'message' => 'Orders fetched',
        'data' => $result
    ], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'status' => false,
        'success' => false,
        'message' => 'Server error: ' . $e->getMessage(),
        'data' => []
    ]);
}
