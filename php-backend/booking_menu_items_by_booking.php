<?php
require_once __DIR__ . "/middleware.php";

$bookingId = (int)($_GET['booking_id'] ?? 0);

if ($bookingId <= 0) {
    echo json_encode([
        "success" => false,
        "message" => "Invalid booking id"
    ]);
    exit;
}

if (($GLOBALS['AUTH_ROLE'] ?? '') === 'User') {
    $ownStmt = $pdo->prepare("SELECT user_id FROM event_bookings WHERE booking_id = ?");
    $ownStmt->execute([$bookingId]);
    $ownerId = $ownStmt->fetchColumn();
    if ($ownerId === false || (int)$ownerId !== (int)($GLOBALS['AUTH_USER_ID'] ?? 0)) {
        http_response_code(403);
        echo json_encode(["success" => false, "message" => "Forbidden"]);
        exit;
    }
}

$stmt = $pdo->prepare("
    SELECT 
        menu_item_id,
        quantity
    FROM booking_menu_items
    WHERE booking_id = ?
");

$stmt->execute([$bookingId]);

echo json_encode([
    "success" => true,
    "data" => $stmt->fetchAll(PDO::FETCH_ASSOC)
]);
