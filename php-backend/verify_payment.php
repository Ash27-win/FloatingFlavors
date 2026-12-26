<?php
require_once __DIR__ . "/middleware.php";
header("Content-Type: application/json");

// Read POST inputs
$reference_id = $_POST['reference_id'] ?? '';
$client_status = $_POST['payment_status'] ?? ''; // 'SUCCESS', 'FAILED', or 'CANCELLED'

if (empty($reference_id) || empty($client_status)) {
    echo json_encode([
        "success" => false,
        "message" => "Missing reference ID or payment status."
    ]);
    exit;
}

try {
    // 1. Fetch transaction and prevent duplicate processing
    $txnStmt = $pdo->prepare("SELECT * FROM payment_transactions WHERE reference_id = ? LIMIT 1");
    $txnStmt->execute([$reference_id]);
    $transaction = $txnStmt->fetch(PDO::FETCH_ASSOC);

    if (!$transaction) {
        throw new Exception("Transaction not found for reference: $reference_id");
    }

    if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User' && (int) $transaction['user_id'] !== (int) ($GLOBALS['AUTH_USER_ID'] ?? 0)) {
        http_response_code(403);
        echo json_encode(["success" => false, "message" => "Forbidden: transaction does not belong to user."]);
        exit;
    }

    if ($transaction['payment_status'] !== 'PENDING') {
        throw new Exception("Duplicate payment request. Transaction is already " . $transaction['payment_status'] . ".");
    }

    // 2. BEGIN DATABASE TRANSACTION
    $pdo->beginTransaction();

    if ($client_status === 'SUCCESS') {
        // Securely transition transaction state to SUCCESS
        $updateTxn = $pdo->prepare("
            UPDATE payment_transactions 
            SET payment_status = 'SUCCESS' 
            WHERE reference_id = ?
        ");
        $updateTxn->execute([$reference_id]);

        $userId = $transaction['user_id'];

        // Get plan ID and pending membership row for this user
        $membStmt = $pdo->prepare("
            SELECT um.id, um.plan_id, mp.duration_months 
            FROM user_memberships um
            JOIN membership_plans mp ON mp.id = um.plan_id
            WHERE um.user_id = ? AND um.status = 'PENDING'
            ORDER BY um.id DESC 
            LIMIT 1
        ");
        $membStmt->execute([$userId]);
        $pendingMembership = $membStmt->fetch(PDO::FETCH_ASSOC);

        if (!$pendingMembership) {
            throw new Exception("No pending membership found for this user.");
        }

        $membershipId = $pendingMembership['id'];
        $durationMonths = intval($pendingMembership['duration_months']);

        // Check if there is an existing ACTIVE membership
        $activeStmt = $pdo->prepare("
            SELECT end_date 
            FROM user_memberships 
            WHERE user_id = ? AND status = 'ACTIVE' 
            ORDER BY end_date DESC 
            LIMIT 1
        ");
        $activeStmt->execute([$userId]);
        $activeMembership = $activeStmt->fetch(PDO::FETCH_ASSOC);

        $startDate = date('Y-m-d');
        if ($activeMembership) {
            // Queueing Logic: Start the new membership after current plan expiry
            $startDate = $activeMembership['end_date'];
        }

        // Calculate end_date based on duration_months
        $endDate = date('Y-m-d', strtotime("+$durationMonths months", strtotime($startDate)));

        // Activate the pending membership
        $activateMemb = $pdo->prepare("
            UPDATE user_memberships 
            SET status = 'ACTIVE', start_date = ?, end_date = ? 
            WHERE id = ?
        ");
        $activateMemb->execute([$startDate, $endDate, $membershipId]);

        $pdo->commit();

        echo json_encode([
            "success" => true,
            "status" => "ACTIVE",
            "start_date" => $startDate,
            "end_date" => $endDate,
            "message" => "Payment verified successfully. Membership is now active."
        ]);

    } else {
        // Payment failed or was cancelled
        $finalStatus = ($client_status === 'CANCELLED') ? 'FAILED' : 'FAILED';
        $finalMembStatus = ($client_status === 'CANCELLED') ? 'CANCELLED' : 'PAYMENT_FAILED';

        $updateTxn = $pdo->prepare("
            UPDATE payment_transactions 
            SET payment_status = ? 
            WHERE reference_id = ?
        ");
        $updateTxn->execute([$finalStatus, $reference_id]);

        // Find the pending membership and update status
        $updateMemb = $pdo->prepare("
            UPDATE user_memberships 
            SET status = ? 
            WHERE user_id = ? AND status = 'PENDING'
        ");
        $updateMemb->execute([$finalMembStatus, $transaction['user_id']]);

        $pdo->commit();

        echo json_encode([
            "success" => false,
            "message" => "Payment failed or cancelled. Membership not activated."
        ]);
    }

} catch (Exception $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    echo json_encode([
        "success" => false,
        "message" => $e->getMessage()
    ]);
}
