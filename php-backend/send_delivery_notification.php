<?php
// send_delivery_notification.php
require_once "config.php";
require_once "send_notification_helper.php";
require_once "utils.php"; 

header('Content-Type: application/json; charset=utf-8');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success'=>false,'message'=>'Method not allowed']);
    exit;
}

// 1. Authenticate Admin
$token = getBearerToken();
if (!$token) {
    http_response_code(401);
    echo json_encode(['success'=>false, 'message'=>'Unauthorized']);
    exit;
}

try {
    $decoded = decode_jwt($token);
    if ($decoded['role'] !== 'Admin') {
        throw new Exception("Only Admins can send push notifications.");
    }
} catch (Exception $e) {
    http_response_code(403);
    echo json_encode(['success'=>false, 'message'=>'Forbidden: ' . $e->getMessage()]);
    exit;
}

// 2. Parse Input
$input = json_decode(file_get_contents('php://input'), true);
$targetType = $input['target_type'] ?? 'single'; // 'single', 'multiple', 'broadcast'
$partnerIds = $input['partner_ids'] ?? []; // Array of IDs, e.g. [4, 5]
$title = $input['title'] ?? '';
$body = $input['body'] ?? '';
$type = $input['type'] ?? 'GENERAL'; // ORDER_ASSIGNED, COMPLIANCE_ALERT, etc.
$referenceId = $input['reference_id'] ?? 0;

if (empty($title) || empty($body)) {
    http_response_code(400);
    echo json_encode(['success'=>false, 'message'=>'Title and body are required.']);
    exit;
}

try {
    $count = 0;
    
    if ($targetType === 'broadcast') {
        // Fetch all active Delivery Partners
        $stmt = $pdo->prepare("SELECT id FROM users WHERE role = 'Delivery'");
        $stmt->execute();
        $users = $stmt->fetchAll(PDO::FETCH_COLUMN);
        
        foreach ($users as $uid) {
            sendNotification($uid, 'Delivery', $title, $body, $type, $referenceId, ['screen' => 'DeliveryNotifications']);
            $count++;
        }
    } else {
        // Single or Multiple
        if (empty($partnerIds) || !is_array($partnerIds)) {
            http_response_code(400);
            echo json_encode(['success'=>false, 'message'=>'partner_ids array is required for targeted notifications.']);
            exit;
        }
        
        foreach ($partnerIds as $uid) {
            sendNotification($uid, 'Delivery', $title, $body, $type, $referenceId, ['screen' => 'DeliveryNotifications']);
            $count++;
        }
    }

    echo json_encode([
        'success' => true, 
        'message' => "Successfully pushed notification to $count delivery partner(s)."
    ]);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['success'=>false, 'message'=>'Push notification failed', 'error'=>$e->getMessage()]);
}
?>
