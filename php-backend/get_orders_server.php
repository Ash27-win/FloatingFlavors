<?php
// get_orders_server.php
require_once __DIR__ . '/middleware.php';
require_once __DIR__ . '/order_payment_helpers.php';

if (($GLOBALS['AUTH_ROLE'] ?? '') !== 'Admin') {
    http_response_code(403);
    echo json_encode(['status' => false, 'success' => false, 'message' => 'Admin access only', 'data' => []]);
    exit;
}

try {
    $query = isset($_GET['query']) ? trim($_GET['query']) : '';
    $status = isset($_GET['status']) ? trim($_GET['status']) : '';
    $limit = isset($_GET['limit']) ? (int) $_GET['limit'] : 20;
    $offset = isset($_GET['offset']) ? (int) $_GET['offset'] : 0;

    if ($limit <= 0) $limit = 20;
    if ($offset < 0) $offset = 0;

    $wheres = [];
    $params = [];

    if ($status !== '') {
        $statusLower = strtolower($status);
        if ($statusLower === 'done') $statusLower = 'completed';
        $wheres[] = 'LOWER(o.status) = :status';
        $params[':status'] = $statusLower;
    }

    if ($query !== '') {
        $wheres[] = "(CAST(o.id AS CHAR) LIKE :q OR LOWER(o.customer_name) LIKE :q OR EXISTS(
            SELECT 1 FROM order_items oi WHERE oi.order_id = o.id AND LOWER(oi.name) LIKE :q
        ))";
        $params[':q'] = '%' . strtolower($query) . '%';
    }

    $whereSql = !empty($wheres) ? ('WHERE ' . implode(' AND ', $wheres)) : '';

    $countSql = "SELECT COUNT(*) as cnt FROM orders o $whereSql";
    $countStmt = $pdo->prepare($countSql);
    $countStmt->execute($params);
    $total = (int) $countStmt->fetchColumn();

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
        $whereSql
        ORDER BY o.id DESC
        LIMIT :limit OFFSET :offset
    ";

    $stmt = $pdo->prepare($sql);
    foreach ($params as $k => $v) {
        $stmt->bindValue($k, $v);
    }
    $stmt->bindValue(':limit', $limit, PDO::PARAM_INT);
    $stmt->bindValue(':offset', $offset, PDO::PARAM_INT);
    $stmt->execute();
    $orders = $stmt->fetchAll(PDO::FETCH_ASSOC);

    $result = [];

    foreach ($orders as $row) {
        $orderId = (int) $row['id'];

        $itemStmt = $pdo->prepare('SELECT name, qty FROM order_items WHERE order_id = :oid');
        $itemStmt->execute([':oid' => $orderId]);
        $items = $itemStmt->fetchAll(PDO::FETCH_ASSOC);

        $itemList = array_map(static function ($i) {
            return ['name' => (string) ($i['name'] ?? ''), 'qty' => (int) ($i['qty'] ?? 0)];
        }, $items);

        $ts = formatOrderTimestamps($row['created_at'] ?? null);
        $paymentInfo = getOrderPaymentInfo($pdo, $orderId, $row);

        $result[] = [
            'id' => (string) $row['id'],
            'customer_name' => (string) ($row['customer_name'] ?? ''),
            'items' => $itemList,
            'status' => (string) ($row['status'] ?? ''),
            'created_at' => $ts['created_at'],
            'time_ago' => $ts['time_ago'],
            'distance' => (string) ($row['distance'] ?? ''),
            'amount' => (string) ($row['amount'] ?? '0'),
            'delivery_partner_id' => $row['delivery_partner_id'] !== null ? (string) $row['delivery_partner_id'] : null,
            'delivery_address' => (string) ($row['delivery_address'] ?? ''),
            'customer_phone' => (string) ($row['customer_phone'] ?? ''),
            'payment_method' => $paymentInfo['payment_method'],
            'txn_id' => $paymentInfo['txn_id'],
        ];
    }

    header('Content-Type: application/json; charset=utf-8');
    echo json_encode([
        'status' => true,
        'success' => true,
        'message' => 'Orders fetched',
        'data' => $result,
        'meta' => [
            'total' => $total,
            'limit' => $limit,
            'offset' => $offset
        ]
    ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'status' => false,
        'success' => false,
        'message' => 'Server error',
        'error' => $e->getMessage(),
        'data' => []
    ]);
}
