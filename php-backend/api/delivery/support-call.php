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
    $category = $_POST['category'] ?? 'General Support';
    
    // Log the support call request (simple logging for now)
    $stmt = $pdo->prepare("INSERT INTO support_logs (user_id, type, category) VALUES (?, 'CALL', ?)");
    $stmt->execute([$user_id, $category]);

    echo json_encode([
        'status' => true,
        'message' => 'Support call request logged successfully',
        'data' => [
            'id' => $pdo->lastInsertId(),
            'support_number' => '+91 99999 99999' // Dummy support number
        ]
    ]);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['status' => false, 'message' => 'Call request failed', 'error' => $e->getMessage()]);
}
?>
