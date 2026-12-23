<?php
// test_analytics_standalone.php
require_once "config.php"; 

header("Content-Type: text/plain");

// MOCK ADMIN
$admin_id = 1;
$auth_role = 'Admin';

try {
    // 2. Determine Time Period
    $period = $_GET['period'] ?? 'year';
    echo "Testing Period: $period\n";
    
    $endDate = date('Y-m-d H:i:s'); 
    $startDate = date('Y-m-d 00:00:00', strtotime('-7 days')); 
    $groupBy = 'DATE'; 

    switch ($period) {
        case 'today':
            $startDate = date('Y-m-d 00:00:00'); 
            $groupBy = 'HOUR';
            break;
        case 'week':
            $startDate = date('Y-m-d 00:00:00', strtotime('-7 days'));
            $groupBy = 'DATE';
            break;
        case 'month':
            $startDate = date('Y-m-d 00:00:00', strtotime('-30 days'));
            $groupBy = 'DATE';
            break;
        case 'year':
            $startDate = date('Y-m-d 00:00:00', strtotime('-1 year'));
            $groupBy = 'MONTH';
            break;
    }

    echo "Date Range: $startDate to $endDate\n";

    // Revenue & Orders
    $metricsSql = "SELECT COUNT(*) as total_orders, COALESCE(SUM(amount), 0) as total_revenue 
                   FROM orders 
                   WHERE status IN ('DELIVERED', 'COMPLETED') 
                   AND created_at >= ? AND created_at <= ?";
    $metricsStmt = $pdo->prepare($metricsSql);
    $metricsStmt->execute([$startDate, $endDate]);
    $periodMetrics = $metricsStmt->fetch(PDO::FETCH_ASSOC);

    // Graph
    $graphData = [];
    if ($groupBy === 'HOUR') {
        $graphSql = "SELECT DATE_FORMAT(created_at, '%H:00') as label, SUM(amount) as value 
                     FROM orders WHERE status IN ('DELIVERED', 'COMPLETED') AND created_at >= ? 
                     GROUP BY HOUR(created_at) ORDER BY created_at ASC";
    } elseif ($groupBy === 'MONTH') {
        $graphSql = "SELECT DATE_FORMAT(created_at, '%Y-%m') as label, SUM(amount) as value 
                     FROM orders WHERE status IN ('DELIVERED', 'COMPLETED') AND created_at >= ? 
                     GROUP BY MONTH(created_at) ORDER BY created_at ASC";
    } else {
        $graphSql = "SELECT DATE(created_at) as label, SUM(amount) as value 
                     FROM orders WHERE status IN ('DELIVERED', 'COMPLETED') AND created_at >= ? 
                     GROUP BY DATE(created_at) ORDER BY created_at ASC";
    }
    $graphStmt = $pdo->prepare($graphSql);
    $graphStmt->execute([$startDate]);
    $graphData = $graphStmt->fetchAll(PDO::FETCH_ASSOC);

    // Top Items
    $topItemSql = "SELECT name, SUM(qty) as total_qty
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status IN ('DELIVERED', 'COMPLETED') AND o.created_at >= ?
        GROUP BY name
        ORDER BY total_qty DESC
        LIMIT 5";
    $topStmt = $pdo->prepare($topItemSql);
    $topStmt->execute([$startDate]);
    $topItems = $topStmt->fetchAll(PDO::FETCH_ASSOC);

    // Peak Hours
    $peakSql = "SELECT DATE_FORMAT(created_at, '%H:00') as hour_slot, COUNT(*) as order_count
        FROM orders WHERE created_at >= ?
        GROUP BY HOUR(created_at) ORDER BY order_count DESC LIMIT 5";
    $peakStmt = $pdo->prepare($peakSql);
    $peakStmt->execute([$startDate]);
    $peakHours = $peakStmt->fetchAll(PDO::FETCH_ASSOC);

    // Output
    echo json_encode([
        'totals' => $periodMetrics,
        'graph' => $graphData,
        'top_items' => $topItems,
        'peak_hours' => $peakHours
    ], JSON_PRETTY_PRINT);

} catch (PDOException $e) {
    echo "DB Error: " . $e->getMessage();
}
?>
