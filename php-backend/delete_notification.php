<?php
// delete_notification.php
require_once "config.php";
require_once "utils.php"; 

header('Content-Type: application/json; charset=utf-8');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success'=>false,'message'=>'Method not allowed']);
    exit;
}

$input = json_decode(file_get_contents('php://input'), true);

$access_token = getBearerToken();
if (!$access_token) {
    http_response_code(401);
    echo json_encode(['success'=>false,'message'=>'Token missing']);
    exit;
}

try {
    $decoded = decode_jwt($access_token);
    $user_id = $decoded['sub'];
    $role = $decoded['role'];
} catch (Exception $e) {
    http_response_code(401);
    echo json_encode(['success'=>false,'message'=>'Invalid token']);
    exit;
}

$notif_id = isset($input['notification_id']) ? (int)$input['notification_id'] : null;

if (!$notif_id) {
    http_response_code(400);
    echo json_encode(['success'=>false,'message'=>'notification_id is required']);
    exit;
}

try {
    // Delete Single Notification ensuring it belongs to the user
    $stmt = $pdo->prepare("DELETE FROM notifications WHERE id = :nid AND recipient_id = :uid AND recipient_role = :role");
    $stmt->execute([':nid' => $notif_id, ':uid' => $user_id, ':role' => $role]);

    if ($stmt->rowCount() > 0) {
        echo json_encode(['success'=>true, 'message'=>"Notification deleted successfully"]);
    } else {
        http_response_code(404);
        echo json_encode(['success'=>false, 'message'=>"Notification not found or unauthorized"]);
    }

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['success'=>false,'message'=>'DB error','error'=>$e->getMessage()]);
}
?>
