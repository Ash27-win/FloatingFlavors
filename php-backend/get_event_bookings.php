<?php
// ADMIN SEES ALL BOOKINGS; USERS SEE ONLY THEIR OWN BOOKINGS
require_once __DIR__ . '/middleware.php';
requireRole(['Admin', 'User']);
require_once __DIR__ . '/order_payment_helpers.php';

try {
    $authRole = (string) ($GLOBALS['AUTH_ROLE'] ?? '');
    $authUserId = (int) ($GLOBALS['AUTH_USER_ID'] ?? 0);

    if ($authRole === 'User') {
        $stmt = $pdo->prepare('
            SELECT
                booking_id AS id,
                booking_id,
                user_id,
                booking_type,
                event_name,
                company_name,
                people_count,
                employee_count,
                status,
                created_at
            FROM event_bookings
            WHERE user_id = :uid
            ORDER BY booking_id DESC
        ');
        $stmt->execute([':uid' => $authUserId]);
    } else {
        $stmt = $pdo->prepare('
            SELECT
                booking_id AS id,
                booking_id,
                user_id,
                booking_type,
                event_name,
                company_name,
                people_count,
                employee_count,
                status,
                created_at
            FROM event_bookings
            ORDER BY booking_id DESC
        ');
        $stmt->execute();
    }
    $bookings = $stmt->fetchAll(PDO::FETCH_ASSOC);

    foreach ($bookings as &$b) {
        $bookingId = (int) ($b['booking_id'] ?? $b['id'] ?? 0);
        $paymentInfo = getBookingPaymentInfo($pdo, $bookingId);
        $b['payment_method'] = $paymentInfo['payment_method'];
        $b['txn_id'] = $paymentInfo['txn_id'];
    }
    unset($b);

    echo json_encode([
        'status' => true,
        'success' => true,
        'data' => $bookings
    ]);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'status' => false,
        'success' => false,
        'message' => 'Server error: ' . $e->getMessage(),
        'data' => []
    ]);
}
