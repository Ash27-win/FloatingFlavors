<?php
require_once __DIR__ . "/middleware.php";
requireRole(['Admin', 'User']);

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(["success" => false, "message" => "Method not allowed"]);
    exit;
}

$booking_id = $_POST['booking_id'] ?? null;
$txn_id = trim((string) ($_POST['txn_id'] ?? ''));
$method = trim((string) ($_POST['method'] ?? 'ONLINE'));

if (!$booking_id || !ctype_digit((string) $booking_id) || $txn_id === '') {
    http_response_code(400);
    echo json_encode(["success" => false, "message" => "booking_id and txn_id are required"]);
    exit;
}

$bookingIdInt = (int) $booking_id;

try {
    $pdo->beginTransaction();

    $bkStmt = $pdo->prepare("SELECT booking_id, user_id FROM event_bookings WHERE booking_id = ? FOR UPDATE");
    $bkStmt->execute([$bookingIdInt]);
    $booking = $bkStmt->fetch(PDO::FETCH_ASSOC);
    if (!$booking) {
        $pdo->rollBack();
        http_response_code(404);
        echo json_encode(["success" => false, "message" => "Booking not found"]);
        exit;
    }

    if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User' && (int) $booking['user_id'] !== (int) ($GLOBALS['AUTH_USER_ID'] ?? 0)) {
        $pdo->rollBack();
        http_response_code(403);
        echo json_encode(["success" => false, "message" => "Forbidden: cannot pay another user's booking"]);
        exit;
    }

    $dupStmt = $pdo->prepare("SELECT id FROM payment_transactions WHERE (booking_id = ? AND payment_status IN ('PAID', 'SUCCESS')) OR transaction_id = ? LIMIT 1");
    $dupStmt->execute([$bookingIdInt, $txn_id]);
    if ($dupStmt->fetch()) {
        $pdo->rollBack();
        http_response_code(409);
        echo json_encode(["success" => false, "message" => "Duplicate booking payment or transaction_id"]);
        exit;
    }

    $stmt = $pdo->prepare("
      INSERT INTO payment_transactions
      (booking_id, transaction_id, payment_method, payment_status)
      VALUES (?, ?, ?, 'PAID')
    ");
    $stmt->execute([$bookingIdInt, $txn_id, $method]);
    $pdo->commit();

    echo json_encode(["success" => true]);
} catch (Exception $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    http_response_code(500);
    echo json_encode(["success" => false, "message" => "Payment update failed"]);
}
