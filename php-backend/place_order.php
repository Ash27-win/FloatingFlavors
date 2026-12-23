<?php
require_once "config.php";
require_once "middleware.php";   // JWT required (was completely unauthenticated)
header("Content-Type: application/json");

// Read inputs
$user_id = $_POST['user_id'] ?? 0;
$payment = $_POST['payment_method'] ?? '';

// SECURITY: a customer may only place orders for themselves (ignore client-supplied user_id).
if (($GLOBALS['AUTH_ROLE'] ?? '') !== 'Admin') {
    $user_id = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);
}

if ($user_id <= 0) {
    echo json_encode([
        "success" => false,
        "message" => "Invalid user id"
    ]);
    exit;
}

try {
    $pdo->beginTransaction();

    /* -------------------------------------------------
       1️⃣ FETCH USER (REAL CUSTOMER NAME)
    ------------------------------------------------- */
    $userStmt = $pdo->prepare("SELECT name FROM users WHERE id = ?");
    $userStmt->execute([$user_id]);
    $user = $userStmt->fetch(PDO::FETCH_ASSOC);

    if (!$user) {
        throw new Exception("User not found");
    }

    $customerName = $user['name'];

    /* -------------------------------------------------
       2️⃣ FETCH USER CART
    ------------------------------------------------- */
    $cartStmt = $pdo->prepare("SELECT id FROM cart WHERE user_id = ?");
    $cartStmt->execute([$user_id]);
    $cart = $cartStmt->fetch(PDO::FETCH_ASSOC);

    if (!$cart) {
        throw new Exception("Cart not found");
    }

    $cart_id = $cart['id'];

    /* -------------------------------------------------
       3️⃣ FETCH CART ITEMS
    ------------------------------------------------- */
    $itemStmt = $pdo->prepare("
        SELECT 
            ci.menu_item_id,
            m.name,
            ci.quantity,
            m.price AS price
        FROM cart_items ci
        JOIN menu_items m ON m.id = ci.menu_item_id
        WHERE ci.cart_id = ?
    ");
    $itemStmt->execute([$cart_id]);

    $cartItems = $itemStmt->fetchAll(PDO::FETCH_ASSOC);

    if (empty($cartItems)) {
        throw new Exception("Cart is empty");
    }

    /* -------------------------------------------------
       4️⃣ CALCULATE TOTAL AMOUNT
    ------------------------------------------------- */
    $totalAmount = 0;
    foreach ($cartItems as $item) {
        $totalAmount += $item['quantity'] * $item['price'];
    }

    // Server-side Membership Discount Validation
    $membStmt = $pdo->prepare("
        SELECT mp.discount_percentage, mp.free_delivery 
        FROM user_memberships um
        JOIN membership_plans mp ON mp.id = um.plan_id
        WHERE um.user_id = ? AND um.status = 'ACTIVE'
        LIMIT 1
    ");
    $membStmt->execute([$user_id]);
    $activeMemb = $membStmt->fetch(PDO::FETCH_ASSOC);

    if ($activeMemb) {
        $discountPct = intval($activeMemb['discount_percentage']);
        $discountVal = ($totalAmount * $discountPct) / 100;
        $totalAmount -= $discountVal;
    }

    // Server-side Membership Bundle Integration
    $includeMembership = filter_var($_POST['include_membership'] ?? false, FILTER_VALIDATE_BOOLEAN);
    $membershipPlanId = intval($_POST['membership_plan_id'] ?? 0);

    if ($includeMembership && $membershipPlanId > 0) {
        $planStmt = $pdo->prepare("SELECT * FROM membership_plans WHERE id = ? AND is_active = 1 LIMIT 1");
        $planStmt->execute([$membershipPlanId]);
        $plan = $planStmt->fetch(PDO::FETCH_ASSOC);
        
        if ($plan) {
            $membershipPrice = floatval($plan['price']);
            $totalAmount += $membershipPrice; // Add plan cost to final order amount
            
            // Queueing logic: start after current end date if exists
            $activeStmt = $pdo->prepare("
                SELECT end_date 
                FROM user_memberships 
                WHERE user_id = ? AND status = 'ACTIVE' 
                ORDER BY end_date DESC 
                LIMIT 1
            ");
            $activeStmt->execute([$user_id]);
            $currentActive = $activeStmt->fetch(PDO::FETCH_ASSOC);

            $startDate = date('Y-m-d');
            if ($currentActive) {
                $startDate = $currentActive['end_date'];
            }
            $durationMonths = intval($plan['duration_months']);
            $endDate = date('Y-m-d', strtotime("+$durationMonths months", strtotime($startDate)));

            // Insert dynamic membership record
            $insertMemb = $pdo->prepare("
                INSERT INTO user_memberships (user_id, plan_id, status, start_date, end_date)
                VALUES (?, ?, 'ACTIVE', ?, ?)
            ");
            $insertMemb->execute([$user_id, $membershipPlanId, $startDate, $endDate]);
        }
    }

    /* -------------------------------------------------
    5️⃣ INSERT INTO ORDERS TABLE (FIXED)
    ------------------------------------------------- */

    $user_address_id = $_POST['user_address_id'] ?? null;

    if (empty($user_address_id) || !is_numeric($user_address_id)) {
        throw new Exception("Address not selected or invalid");
    }

    $orderStmt = $pdo->prepare("
        INSERT INTO orders (
            customer_name,
            status,
            amount,
            user_id,
            user_address_id
            )
        VALUES (?, 'pending', ?, ?, ?)
    ");

    $orderStmt->execute([
        $customerName,
        $totalAmount,
        $user_id,
        $user_address_id
    ]);



    $order_id = $pdo->lastInsertId();

    /* -------------------------------------------------
       6️⃣ INSERT INTO ORDER_ITEMS TABLE
    ------------------------------------------------- */
    $orderItemStmt = $pdo->prepare("
        INSERT INTO order_items (order_id, name, qty)
        VALUES (?, ?, ?)
    ");

    foreach ($cartItems as $item) {
        $orderItemStmt->execute([
            $order_id,
            $item['name'],
            $item['quantity']
        ]);
    }

    /* -------------------------------------------------
       7️⃣ VALIDATE & DEDUCT STOCK (ATOMIC INSIDE TX)
    ------------------------------------------------- */
    $lowStockAlerts = [];
    foreach ($cartItems as $item) {
        $itemId = $item['menu_item_id'];
        $qty = (int) $item['quantity'];

        $checkLimit = $pdo->prepare("SELECT name, stock, is_available FROM menu_items WHERE id = ? FOR UPDATE");
        $checkLimit->execute([$itemId]);
        $limitRow = $checkLimit->fetch(PDO::FETCH_ASSOC);

        if (!$limitRow || (int) $limitRow['is_available'] === 0 || (int) $limitRow['stock'] < $qty) {
            throw new Exception("Insufficient stock for item: " . ($limitRow['name'] ?? $item['name']));
        }

        $pdo->prepare("UPDATE menu_items SET stock = stock - ? WHERE id = ?")->execute([$qty, $itemId]);

        $newStock = (int) $limitRow['stock'] - $qty;
        if ($newStock <= 0) {
            $pdo->prepare("UPDATE menu_items SET is_available = 0 WHERE id = ?")->execute([$itemId]);
        }
        if ($newStock < 5) {
            $lowStockAlerts[] = ['id' => $itemId, 'name' => $limitRow['name'], 'stock' => $newStock];
        }
    }

    /* -------------------------------------------------
       8️⃣ CLEAR USER CART
    ------------------------------------------------- */
    $clearStmt = $pdo->prepare("
        DELETE ci FROM cart_items ci
        WHERE ci.cart_id = ?
    ");
    $clearStmt->execute([$cart_id]);

    $pdo->commit();

    /* ================= 🔔 NOTIFICATION TRIGGER ================= */
    require_once "send_notification_helper.php";
    $adminId = 1;

    sendNotification(
        $adminId,
        'Admin',
        "New Order #$order_id Received! 🆕",
        "Customer $user_id has placed a new order of ₹$totalAmount.",
        "ORDER_PLACED",
        $order_id,
        ['screen' => 'AdminOrderDetails']
    );

    foreach ($lowStockAlerts as $alert) {
        sendNotification(
            $adminId,
            'Admin',
            "Low Stock Alert: {$alert['name']} ⚠️",
            "Only {$alert['stock']} left! Re-stock immediately.",
            "LOW_STOCK",
            $alert['id'],
            ['screen' => 'AdminMenu']
        );
    }
    /* ================================================================= */

    echo json_encode(['success' => true, 'message' => 'Order placed successfully', 'order_id' => $order_id]);

} catch (Exception $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    echo json_encode([
        "success" => false,
        "message" => $e->getMessage()
    ]);
}
