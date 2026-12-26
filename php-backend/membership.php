<?php
header("Content-Type: application/json");
require_once __DIR__ . "/middleware.php";

$authUserId = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);
$authRole = (string)($GLOBALS['AUTH_ROLE'] ?? '');
$requestedId = intval($_GET['user_id'] ?? 0);

if ($authRole === 'User') {
    if ($requestedId > 0 && $requestedId !== $authUserId) {
        http_response_code(403);
        echo json_encode(["success" => false, "message" => "Forbidden: cannot access another user's membership"]);
        exit;
    }
    $user_id = $authUserId;
} else {
    $user_id = $requestedId > 0 ? $requestedId : $authUserId;
}

// ---------- CURRENT PLAN ----------
$currentStmt = $pdo->prepare("
    SELECT um.*, mp.*
    FROM user_memberships um
    JOIN membership_plans mp ON mp.id = um.plan_id
    WHERE um.user_id = ? AND um.status = 'ACTIVE'
    LIMIT 1
");
$currentStmt->execute([$user_id]);
$currentPlan = $currentStmt->fetch(PDO::FETCH_ASSOC);

// 🔥 FIX HERE
if ($currentPlan === false) {
    $currentPlan = null;
}


// ---------- AVAILABLE PLANS ----------
$plansStmt = $pdo->prepare("
    SELECT * FROM membership_plans
    WHERE is_active = 1
");
$plansStmt->execute();
$plans = $plansStmt->fetchAll(PDO::FETCH_ASSOC);

// ---------- RESPONSE ----------
echo json_encode([
    "currentPlan" => $currentPlan,
    "availablePlans" => $plans
]);
