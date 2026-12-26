<?php
require_once __DIR__ . "/middleware.php";

$authRole = $GLOBALS['AUTH_ROLE'] ?? '';
$authUserId = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);

// Accept either form-encoded or JSON body (the app sends JSON).
$input = json_decode(file_get_contents('php://input'), true);
if (!is_array($input)) $input = [];
$user_id = isset($_POST['user_id']) ? (int)$_POST['user_id'] : (isset($input['user_id']) ? (int)$input['user_id'] : 0);

// Non-admin users can only delete their own account.
if ($authRole !== 'Admin') {
    $user_id = $authUserId;
}

if ($user_id <= 0) {
    http_response_code(400);
    echo json_encode([
        "success" => false,
        "message" => "User ID required"
    ]);
    exit;
}

$uploadsRoot = realpath(__DIR__ . '/uploads');
$filesToDelete = [];

try {
    $pdo->beginTransaction();

    // Lock user row to prevent race/duplicate deletion
    $chk = $pdo->prepare("SELECT id FROM users WHERE id = ? FOR UPDATE");
    $chk->execute([$user_id]);
    if (!$chk->fetch()) {
        $pdo->rollBack();
        http_response_code(404);
        echo json_encode(["success" => false, "message" => "Account not found"]);
        exit;
    }

    // Collect personal uploaded files before removing DB rows
    $pStmt = $pdo->prepare("SELECT profile_image FROM user_profiles WHERE user_id = ?");
    $pStmt->execute([$user_id]);
    if ($pImg = $pStmt->fetchColumn()) $filesToDelete[] = $pImg;

    $dpStmt = $pdo->prepare("SELECT profile_image, vehicle_image FROM delivery_profiles WHERE user_id = ?");
    $dpStmt->execute([$user_id]);
    if ($dpRow = $dpStmt->fetch(PDO::FETCH_ASSOC)) {
        if (!empty($dpRow['profile_image'])) $filesToDelete[] = $dpRow['profile_image'];
        if (!empty($dpRow['vehicle_image'])) $filesToDelete[] = $dpRow['vehicle_image'];
    }

    $ddStmt = $pdo->prepare("SELECT document_path FROM delivery_documents WHERE user_id = ?");
    $ddStmt->execute([$user_id]);
    foreach ($ddStmt->fetchAll(PDO::FETCH_COLUMN) as $docPath) {
        if (!empty($docPath)) $filesToDelete[] = $docPath;
    }

    // Explicitly revoke tokens and delete personal/non-financial records lacking FKs
    $pdo->prepare("DELETE FROM refresh_tokens WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM fcm_tokens WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM cart_items WHERE cart_id IN (SELECT id FROM cart WHERE user_id = ?)")->execute([$user_id]);
    $pdo->prepare("DELETE FROM cart WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM notifications WHERE recipient_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM user_memberships WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM booking_menu_items WHERE booking_id IN (SELECT booking_id FROM event_bookings WHERE user_id = ?)")->execute([$user_id]);
    $pdo->prepare("DELETE FROM event_bookings WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM user_addresses WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM user_profiles WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM delivery_documents WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM delivery_profiles WHERE user_id = ?")->execute([$user_id]);
    $pdo->prepare("DELETE FROM food_reviews WHERE user_id = ?")->execute([$user_id]);

    // Anonymize PII on retained orders (preserves orders, order_items, payment_transactions for recordkeeping)
    $pdo->prepare("UPDATE orders SET customer_name = 'Deleted User', delivery_address = '' WHERE user_id = ?")->execute([$user_id]);

    // Delete user account
    $stmt = $pdo->prepare("DELETE FROM users WHERE id = ?");
    $stmt->execute([$user_id]);

    $pdo->commit();

    // Unlink personal uploaded files safely within uploads/ root
    if ($uploadsRoot !== false) {
        foreach ($filesToDelete as $rel) {
            $candidate = realpath(__DIR__ . '/' . ltrim((string)$rel, '/\\'));
            if ($candidate !== false && strpos($candidate, $uploadsRoot) === 0 && is_file($candidate)) {
                @unlink($candidate);
            }
        }
    }

    echo json_encode([
        "success" => true,
        "message" => "Account deleted successfully"
    ]);
} catch (Exception $e) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Account deletion failed"
    ]);
}
