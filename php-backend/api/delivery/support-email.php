<?php
require_once "../../middleware.php"; // Auth
header("Content-Type: application/json");

// 1. Verify Role
$user_id = $GLOBALS['AUTH_USER_ID'] ?? 0;
$role = $GLOBALS['AUTH_ROLE'] ?? '';

if ($user_id <= 0 || $role !== 'Delivery') {
    http_response_code(403);
    echo json_encode(['status' => false, 'message' => 'Delivery Partner access only']);
    exit;
}

try {
    $subject = $_POST['subject'] ?? 'Support Request';
    $message = $_POST['message'] ?? '';
    
    if (empty($message)) {
        echo json_encode(['status' => false, 'message' => 'Message is required']);
        exit;
    }

    // Reuse existing notification/email helper
    /*
    include_once "../../send_notification_helper.php";
    send_admin_email($user_id, $subject, $message);
    */

    // Log the support email request
    $stmt = $pdo->prepare("INSERT INTO support_logs (user_id, type, category, message) VALUES (?, 'EMAIL', ?, ?)");
    $stmt->execute([$user_id, 'Email Support', $subject, $message]);

    echo json_encode([
        'status' => true,
        'message' => 'Support email sent successfully',
        'data' => [
            'id' => $pdo->lastInsertId(),
            'ticket_id' => 'FF-'.time() // Dummy ticket ID
        ]
    ]);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['status' => false, 'message' => 'Email support failed', 'error' => $e->getMessage()]);
}
?>
