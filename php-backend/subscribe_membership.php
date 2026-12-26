<?php
require_once __DIR__ . "/middleware.php";
header("Content-Type: application/json");

// Read POST inputs
$user_id = intval($_POST['user_id'] ?? 0);
if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User') {
    $user_id = (int) ($GLOBALS['AUTH_USER_ID'] ?? 0);
}
$plan_id = intval($_POST['plan_id'] ?? 0);

if ($user_id <= 0 || $plan_id <= 0) {
    echo json_encode([
        "success" => false,
        "message" => "Invalid parameters"
    ]);
    exit;
}

try {
    // 1. AUTO-EXPIRE memberships older than current date
    $pdo->prepare("
        UPDATE user_memberships 
        SET status = 'EXPIRED' 
        WHERE status = 'ACTIVE' AND end_date < CURRENT_DATE
    ")->execute();

    // 2. CLEAN UP stale PENDING transactions & memberships older than 15 minutes
    $pdo->prepare("
        DELETE FROM payment_transactions 
        WHERE payment_status = 'PENDING' AND created_at < DATE_SUB(NOW(), INTERVAL 15 MINUTE)
    ")->execute();
    
    $pdo->prepare("
        DELETE FROM user_memberships 
        WHERE status = 'PENDING' AND created_at < DATE_SUB(NOW(), INTERVAL 15 MINUTE)
    ")->execute();

    // 3. FETCH PLAN DETAILS
    $planStmt = $pdo->prepare("SELECT * FROM membership_plans WHERE id = ? AND is_active = 1 LIMIT 1");
    $planStmt->execute([$plan_id]);
    $plan = $planStmt->fetch(PDO::FETCH_ASSOC);

    if (!$plan) {
        throw new Exception("Membership plan not found or inactive.");
    }

    $amount = floatval($plan['price']);
    $planCode = $plan['membership_code'] ?? 'PLAN';

    // 4. GENERATE UNIQUE TRANSACTION REFERENCE
    $referenceId = "TXN_MEMB_" . time() . "_" . rand(1000, 9999);

    // 5. BEGIN TRANSACTION TO PERSIST PENDING STATE
    $pdo->beginTransaction();

    // Insert pending payment transaction
    $txnStmt = $pdo->prepare("
        INSERT INTO payment_transactions (user_id, reference_id, payment_type, payment_status, amount)
        VALUES (?, ?, 'MEMBERSHIP', 'PENDING', ?)
    ");
    $txnStmt->execute([$user_id, $referenceId, $amount]);

    // Insert pending user membership (start_date/end_date placeholder until verified)
    $membershipStmt = $pdo->prepare("
        INSERT INTO user_memberships (user_id, plan_id, status, start_date, end_date)
        VALUES (?, ?, 'PENDING', CURRENT_DATE, CURRENT_DATE)
    ");
    $membershipStmt->execute([$user_id, $plan_id]);

    $pdo->commit();

    // 6. BUILD UPI PAYLOAD WITH tr AND tn FOR TRACEABILITY
    $payeeUpi = "9566617191@okbizaxis";
    $payeeName = rawurlencode("Floating Flavors");
    $txnNote = rawurlencode("Activate Membership Plan - $planCode");
    
    $upiPayload = "upi://pay?pa=$payeeUpi" .
                  "&pn=$payeeName" .
                  "&tn=$txnNote" .
                  "&tr=$referenceId" .
                  "&am=$amount" .
                  "&cu=INR";

    echo json_encode([
        "success" => true,
        "reference_id" => $referenceId,
        "upi_payload" => $upiPayload,
        "amount" => $amount,
        "message" => "Subscription transaction initiated."
    ]);

} catch (Exception $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    echo json_encode([
        "success" => false,
        "message" => $e->getMessage()
    ]);
}
