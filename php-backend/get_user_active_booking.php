<?php
require_once __DIR__ . '/middleware.php';
require_once __DIR__ . '/order_payment_helpers.php';

$userId = $_GET['user_id'] ?? null;
if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User') {
    $userId = (string) ((int) ($GLOBALS['AUTH_USER_ID'] ?? 0));
}

if (!$userId || !ctype_digit((string) $userId)) {
    echo json_encode([
        'status' => false,
        'success' => false,
        'message' => 'User ID required',
        'data' => null
    ]);
    exit;
}

try {
    // Get the latest booking (any status)
    $stmt = $pdo->prepare('
        SELECT * FROM event_bookings
        WHERE user_id = ?
        ORDER BY booking_id DESC
        LIMIT 1
    ');
    $stmt->execute([(int) $userId]);
    $booking = $stmt->fetch(PDO::FETCH_ASSOC);

    if ($booking) {
        $bookingId = (int) ($booking['booking_id'] ?? $booking['id'] ?? 0);
        $paymentInfo = getBookingPaymentInfo($pdo, $bookingId);
        $booking['payment_method'] = $paymentInfo['payment_method'];
        $booking['txn_id'] = $paymentInfo['txn_id'];

        echo json_encode([
            'status' => true,
            'success' => true,
            'has_booking' => true,
            'data' => $booking,
            'can_create_new' => (($booking['status'] ?? '') === 'CANCELLED')
        ]);
    } else {
        echo json_encode([
            'status' => true,
            'success' => true,
            'has_booking' => false,
            'data' => null,
            'can_create_new' => true
        ]);
    }
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'status' => false,
        'success' => false,
        'message' => 'Server error: ' . $e->getMessage(),
        'data' => null
    ]);
}
