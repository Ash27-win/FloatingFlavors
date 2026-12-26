<?php
// get_admin_analytics.php
require_once "middleware.php"; // Admin Token Auth

header("Content-Type: application/json");

// 1. Verify Admin
$admin_id = $GLOBALS['AUTH_USER_ID'] ?? 0;
$auth_role = $GLOBALS['AUTH_ROLE'] ?? '';

if ($admin_id <= 0 || $auth_role !== 'Admin') {
    http_response_code(403);
    echo json_encode(['success' => false, 'message' => 'Admin access only']);
    exit;
}

try {
    // 2. Determine Time Period
    $period = $_GET['period'] ?? 'week'; // today, week, month, year
    
    $endDate = date('Y-m-d H:i:s'); // Now
    $startDate = date('Y-m-d 00:00:00', strtotime('-7 days')); // Default
    $groupBy = 'DATE'; // Default grouping
    $dateFormat = '%Y-%m-%d'; 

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
            $dateFormat = '%Y-%m';
            break;
        default:
            $startDate = date('Y-m-d 00:00:00', strtotime('-7 days'));
            break;
    }

    /* ==========================================================
       3. KEY METRICS (Filtered by Date)
       "How much did I make IN THIS PERIOD?"
    ========================================================== */
    // Revenue & Orders in Period
    $metricsSql = "SELECT 
                    COUNT(*) as total_orders, 
                    COALESCE(SUM(amount), 0) as total_revenue 
                   FROM orders 
                   WHERE status IN ('DELIVERED', 'COMPLETED') 
                   AND created_at >= ? AND created_at <= ?";
    $metricsStmt = $pdo->prepare($metricsSql);
    $metricsStmt->execute([$startDate, $endDate]);
    $periodMetrics = $metricsStmt->fetch(PDO::FETCH_ASSOC);

    // Live Snapshot (Not affected by Date Filter)
    $activeOrders = $pdo->query("SELECT COUNT(*) FROM orders WHERE status IN ('PREPARING', 'OUT_FOR_DELIVERY', 'CONFIRMED')")->fetchColumn();
    $totalUsers = $pdo->query("SELECT COUNT(*) FROM users WHERE role = 'User'")->fetchColumn();
    $lowStock = $pdo->query("SELECT COUNT(*) FROM menu_items WHERE stock < 5 AND is_available = 1")->fetchColumn();

    /* ==========================================================
       4. REVENUE GRAPH (Dynamic Grouping)
    ========================================================== */
    $graphData = [];
    if ($groupBy === 'HOUR') {
        // Hourly (00-23)
        $graphSql = "SELECT DATE_FORMAT(created_at, '%H:00') as label, SUM(amount) as value 
                     FROM orders 
                     WHERE status IN ('DELIVERED', 'COMPLETED') AND created_at >= ? 
                     GROUP BY DATE_FORMAT(created_at, '%H:00') ORDER BY label ASC";
    } elseif ($groupBy === 'MONTH') {
         // Monthly (Jan, Feb)
        $graphSql = "SELECT DATE_FORMAT(created_at, '%Y-%m') as label, SUM(amount) as value 
                     FROM orders 
                     WHERE status IN ('DELIVERED', 'COMPLETED') AND created_at >= ? 
                     GROUP BY DATE_FORMAT(created_at, '%Y-%m') ORDER BY label ASC";
    } else {
        // Daily (Mon, Tue)
        $graphSql = "SELECT DATE(created_at) as label, SUM(amount) as value 
                     FROM orders 
                     WHERE status IN ('DELIVERED', 'COMPLETED') AND created_at >= ? 
                     GROUP BY DATE(created_at) ORDER BY label ASC";
    }

    $graphStmt = $pdo->prepare($graphSql);
    $graphStmt->execute([$startDate]);
    $graphData = $graphStmt->fetchAll(PDO::FETCH_ASSOC);

    /* ==========================================================
       5. TOP SELLING ITEMS (Business Intelligence)
       "What is selling best right now?"
    ========================================================== */
    $topItemSql = "
        SELECT m.name, SUM(oi.qty) as total_qty, SUM(oi.qty * m.price) as total_earnings
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.id
        JOIN menu_items m ON oi.menu_item_id = m.id -- Assuming join via name or id logic, usually ID better but order_items here uses name? 
        -- Wait, order_items in place_order.php only stores Name/Qty. It relies on menu_item_id?
        -- Let's check placement logic. place_order.php does NOT insert menu_item_id into order_items table. It only inserts Name and Qty.
        -- FIX: We will group by Name since we don't have ID in order_items (legacy design).
        -- Ideally we should have menu_item_id in order_items. 
        -- For now, grouping by Name is safe enough for MVP.
        WHERE o.status IN ('DELIVERED', 'COMPLETED') AND o.created_at >= ?
        GROUP BY oi.name
        ORDER BY total_qty DESC
        LIMIT 5
    ";
    // Correction: Let's check if order_items has menu_item_id. 
    // Checking schema... `place_order.php` step 6 INSERT only puts (order_id, name, qty). 
    // So we MUST group by `name`. We can't join menu_items accurately if names changed, but for analytics `name` is fine.
    // We can't calculate exact earnings per item if price changed, but we can estimate or just show Qty.
    // Let's just show Qty for now to be safe.
    
    $topItemSql = "
        SELECT name, SUM(qty) as total_qty
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status IN ('DELIVERED', 'COMPLETED') AND o.created_at >= ?
        GROUP BY name
        ORDER BY total_qty DESC
        LIMIT 5
    ";

    $topStmt = $pdo->prepare($topItemSql);
    $topStmt->execute([$startDate]);
    $topItems = $topStmt->fetchAll(PDO::FETCH_ASSOC);

    /* ==========================================================
       6. PEAK HOURS HEATMAP (Staffing Optimization)
       "When is my restaurant busiest?" (Lifetime or Period?)
       Usually Period is better to catch recent trends.
    ========================================================== */
    $peakSql = "
        SELECT DATE_FORMAT(created_at, '%H:00') as hour_slot, COUNT(*) as order_count
        FROM orders
        WHERE created_at >= ?
        GROUP BY DATE_FORMAT(created_at, '%H:00')
        ORDER BY order_count DESC
        LIMIT 5
    ";
    $peakStmt = $pdo->prepare($peakSql);
    $peakStmt->execute([$startDate]);
    $peakHours = $peakStmt->fetchAll(PDO::FETCH_ASSOC);

    /* ==========================================================
       7. RECENT ORDERS (Live Feed)
    ========================================================== */
    $recentStmt = $pdo->query("SELECT id, customer_name, amount, status, created_at FROM orders ORDER BY id DESC LIMIT 5");
    $recentOrders = $recentStmt->fetchAll(PDO::FETCH_ASSOC);

    /* ==========================================================
       RESPONSE
    ========================================================== */
    echo json_encode([
        'success' => true,
        'period' => $period,
        'totals' => [
            'revenue' => (float)($periodMetrics['total_revenue'] ?? 0),
            'orders' => (int)($periodMetrics['total_orders'] ?? 0),
            'active_orders' => (int)$activeOrders, // Live
            'users' => (int)$totalUsers, // Live
            'low_stock' => (int)$lowStock // Live
        ],
        'revenue_graph' => $graphData,
        'top_items' => $topItems,
        'peak_hours' => $peakHours,
        'recent_orders' => $recentOrders
    ]);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['success' => false, 'message' => 'DB Error', 'error' => $e->getMessage()]);
}
?>
