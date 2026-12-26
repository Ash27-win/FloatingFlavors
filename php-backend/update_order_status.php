<?php
require_once "config.php";
require_once "middleware.php";   // JWT required (was completely unauthenticated — anyone could change any order status)
header("Content-Type: application/json");

// Only staff roles may change order status (never a plain User token).
if (!in_array($GLOBALS['AUTH_ROLE'] ?? '', ['Admin', 'Delivery'], true)) {
    http_response_code(403);
    echo json_encode(["success" => false, "message" => "Not allowed to update order status"]);
    exit;
}

try {
    $input = file_get_contents('php://input');
    $data = json_decode($input, true);

    if (empty($data)) {
        $data = $_POST;
    }

    $orderId = $data['order_id'] ?? null;
    $statusRaw = $data['status'] ?? null;
    $deliveryPartnerId = $data['delivery_partner_id'] ?? null;
    $rejectReason = $data['reject_reason'] ?? null;

    if (!$orderId || !$statusRaw) {
        http_response_code(400);
        echo json_encode([
            "status" => false,
            "success" => false,
            "message" => "order_id and status are required",
            "data" => null
        ]);
        exit;
    }

    // ✅ Normalize
    $status = strtoupper(trim($statusRaw));

    // ✅ Allowed statuses
    $allowed = [
        'PENDING',
        'CONFIRMED',
        'PREPARING',
        'OUT_FOR_DELIVERY',
        'DELIVERED',
        'COMPLETED',
        'REJECTED',
        'CANCELLED'
    ];

    if (!in_array($status, $allowed, true)) {
        http_response_code(400);
        echo json_encode([
            "status" => false,
            "success" => false,
            "message" => "Invalid status: $status",
            "data" => null
        ]);
        exit;
    }

    // Normalize delivery partner
    if ($deliveryPartnerId === '' || $deliveryPartnerId === 0) {
        $deliveryPartnerId = null;
    }

    // ✅ Check if order exists & lock row inside transaction to prevent duplicate stock restoration
    $pdo->beginTransaction();
    $checkStmt = $pdo->prepare("SELECT id, status FROM orders WHERE id = ? FOR UPDATE");
    $checkStmt->execute([$orderId]);
    $existingOrder = $checkStmt->fetch(PDO::FETCH_ASSOC);
    if (!$existingOrder) {
        $pdo->rollBack();
        http_response_code(404);
        echo json_encode([
            "status" => false,
            "success" => false,
            "message" => "Order not found",
            "data" => null
        ]);
        exit;
    }

    $previousStatus = strtoupper(trim((string) ($existingOrder['status'] ?? '')));
    $alreadyCancelledOrRejected = in_array($previousStatus, ['REJECTED', 'CANCELLED'], true);

    /* ================= 🔄 STOCK RESTORATION LOGIC ================= */
    // If order transitions into Rejected/Cancelled for the first time, restore stock.
    if (($status === 'REJECTED' || $status === 'CANCELLED') && !$alreadyCancelledOrRejected) {
        // 1. Get items in this order (order_items stores name and qty)
        $itemsStmt = $pdo->prepare("SELECT name, qty FROM order_items WHERE order_id = ?");
        $itemsStmt->execute([$orderId]);
        $orderItems = $itemsStmt->fetchAll(PDO::FETCH_ASSOC);

        // 2. Restore stock by menu item name
        $restoreStmt = $pdo->prepare("UPDATE menu_items SET stock = stock + ?, is_available = CASE WHEN stock + ? > 0 THEN 1 ELSE is_available END WHERE name = ?");

        foreach ($orderItems as $item) {
            $qty = (int) ($item['qty'] ?? 0);
            if ($qty > 0 && !empty($item['name'])) {
                $restoreStmt->execute([$qty, $qty, $item['name']]);
            }
        }
    }
    /* ============================================================== */

    // ✅ FIXED: Use correct column name 'delivery_partner_id'
    if ($status === 'REJECTED') {
        // For rejected orders
        $stmt = $pdo->prepare(
            "UPDATE orders 
             SET status = :status, 
                 reject_reason = :reject_reason,
                 delivery_partner_id = :dp  -- ✅ FIXED TYPO
             WHERE id = :id"
        );
        $stmt->execute([
            ':status' => $status,
            ':reject_reason' => $rejectReason,
            ':dp' => $deliveryPartnerId,
            ':id' => (int)$orderId
        ]);
    } elseif ($deliveryPartnerId !== null) {
        // For accepted orders with delivery partner
        $stmt = $pdo->prepare(
            "UPDATE orders 
             SET status = :status, 
                 delivery_partner_id = :dp  -- ✅ FIXED TYPO
             WHERE id = :id"
        );
        $stmt->execute([
            ':status' => $status,
            ':dp' => (int)$deliveryPartnerId,
            ':id' => (int)$orderId
        ]);
    } else {
        // For other status updates
        $stmt = $pdo->prepare(
            "UPDATE orders 
             SET status = :status 
             WHERE id = :id"
        );
        $stmt->execute([
            ':status' => $status,
            ':id' => (int)$orderId
        ]);
    }

    // ✅ Get updated order details
    $fetchStmt = $pdo->prepare("SELECT * FROM orders WHERE id = ?");
    $fetchStmt->execute([$orderId]);
    $updatedOrder = $fetchStmt->fetch(PDO::FETCH_ASSOC);
    $pdo->commit();

    // ✅ Success message
    $message = match ($status) {
        'CONFIRMED' => 'Order accepted successfully',
        'OUT_FOR_DELIVERY' => 'Order accepted and assigned to delivery partner',
        'REJECTED' => 'Order rejected successfully',
        'CANCELLED' => 'Order cancelled successfully',
        'COMPLETED', 'DELIVERED' => 'Order marked as delivered',
        default => 'Order status updated successfully'
    };

    /* ================= 🔔 NOTIFICATION TRIGGER (NEW) ================= */
    require_once "send_notification_helper.php";
    
    $notifTitle = "Order Update";
    $notifBody = "Your order #$orderId is now $status";
    $screen = "UserOrderDetails";

    if ($status === 'CONFIRMED') {
        // 1. Notify User (Standard flow below)
        $notifTitle = "Order Accepted 👨‍🍳";
        $notifBody = "The kitchen has accepted your order #$orderId. Cooking started!";
        $screen = "OrderTrackingScreen"; 

        // 2. Broadcast to Delivery Partners (New Flow)
        try {
            // Fetch all unique delivery partner IDs
            $delStmt = $pdo->prepare("SELECT DISTINCT user_id FROM fcm_tokens WHERE role = 'Delivery'");
            $delStmt->execute();
            $delRows = $delStmt->fetchAll(PDO::FETCH_ASSOC);

            foreach ($delRows as $dRow) {
                sendNotification(
                    $dRow['user_id'], 
                    'Delivery', 
                    "New Order Available 📦",
                    "Order #$orderId is ready for pickup. Accept it now!",
                    "NEW_ORDER",
                    $orderId, 
                    ['screen' => 'DeliveryDashboard'] 
                );
            }
        } catch (Exception $e) {
            error_log("Delivery Broadcast Error: " . $e->getMessage());
        }

    } elseif ($status === 'OUT_FOR_DELIVERY') {
        $notifTitle = "Order On The Way 🚚";
        $notifBody = "Your food is out for delivery! Track it live.";
        $screen = "OrderTrackingScreen";
    } elseif ($status === 'DELIVERED') {
        $notifTitle = "Order Delivered ✅";
        $notifBody = "Enjoy your meal! Please rate us.";
    } elseif ($status === 'REJECTED') {
        $notifTitle = "Order Rejected ⚠️";
        $reason = $rejectReason ?: "Unfortunately, we cannot fulfill this order.";
        $notifBody = "Reason: $reason";
        $screen = "UserOrderDetails";
        
    } elseif ($status === 'CANCELLED') {
        $notifTitle = "Order Cancelled ❌";
        $notifBody = "Your order #$orderId has been cancelled.";
    }

    // Fetch user_id for this order to notify them
    $uStmt = $pdo->prepare("SELECT user_id FROM orders WHERE id = ?");
    $uStmt->execute([$orderId]);
    $uRow = $uStmt->fetch(PDO::FETCH_ASSOC);

    if ($uRow) {
        try {
            sendNotification(
                $uRow['user_id'], 
                'User', 
                $notifTitle,
                $notifBody,
                "ORDER_" . strtoupper($status),
                $orderId,
                ['screen' => $screen]
            );
        } catch (Exception $e) {
            error_log("Failed to send push notification to user: " . $e->getMessage());
        }
    }
    /* ================================================================= */

    echo json_encode([
        "status" => true,
        "success" => true,
        "message" => $message,
        "order_id" => (int)$orderId,
        "order_status" => $status,
        "delivery_partner_id" => $deliveryPartnerId,
        "reject_reason" => $rejectReason,
        "data" => $updatedOrder,
        "order" => $updatedOrder
    ]);

} catch (Exception $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    http_response_code(500);
    echo json_encode([
        "status" => false,
        "success" => false,
        "message" => "Server error",
        "data" => null
    ]);
}