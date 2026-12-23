<?php
require_once "config.php";
require_once "middleware.php";   // JWT required (prevent unauthenticated IDOR)
header("Content-Type: application/json");

/* ================= INPUT ================= */
$authRole = $GLOBALS['AUTH_ROLE'] ?? '';
$authUserId = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);

$user_id = $_GET['user_id'] ?? null;

// Non-admin users can only read their own addresses.
if ($authRole !== 'Admin') {
    $user_id = $authUserId;
}

if (!$user_id) {
    echo json_encode([
        "success" => false,
        "message" => "user_id missing"
    ]);
    exit;
}

/* ================= FETCH ADDRESSES ================= */
$stmt = $pdo->prepare("
    SELECT
        id,
        label,
        house,
        area,
        city,
        pincode,
        landmark,
        latitude,
        longitude,
        is_default
    FROM user_addresses
    WHERE user_id = ?
    ORDER BY is_default DESC, id DESC
");

$stmt->execute([$user_id]);
$addresses = $stmt->fetchAll(PDO::FETCH_ASSOC);

/* ================= RESPONSE ================= */
echo json_encode([
    "success" => true,
    "data" => $addresses
]);
