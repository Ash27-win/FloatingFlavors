<?php
require 'config.php';
use Firebase\JWT\JWT;
use Firebase\JWT\Key;

$headers = function_exists('apache_request_headers') ? apache_request_headers() : null;
$auth = null;
if ($headers && isset($headers['Authorization'])) $auth = $headers['Authorization'];
if (!$auth && isset($_SERVER['HTTP_AUTHORIZATION'])) $auth = $_SERVER['HTTP_AUTHORIZATION'];

if (!$auth || !preg_match('/Bearer\s(\S+)/', $auth, $m)) {
    http_response_code(401);
    echo json_encode(['success'=>false,'message'=>'Missing token']);
    exit;
}

$token = $m[1];

try {
    $decoded = JWT::decode($token, new Key(JWT_SECRET, 'HS256'));
    $authSub = isset($decoded->sub) ? (int) $decoded->sub : 0;
    if ($authSub <= 0) {
        http_response_code(401);
        echo json_encode(['success' => false, 'message' => 'Invalid or expired token']);
        exit;
    }

    // Verify account still exists (prevents deleted-account 30-day JWT reuse)
    $uCheck = $pdo->prepare('SELECT id, role FROM users WHERE id = ? LIMIT 1');
    $uCheck->execute([$authSub]);
    $uRow = $uCheck->fetch(PDO::FETCH_ASSOC);
    if (!$uRow) {
        http_response_code(401);
        echo json_encode(['success' => false, 'message' => 'Account no longer active']);
        exit;
    }

    // expose user id and authoritative DB role to downstream code
    $GLOBALS['AUTH_USER_ID'] = (int) $uRow['id'];
    $GLOBALS['AUTH_ROLE'] = (string) $uRow['role'];
} catch (Exception $e) {
    http_response_code(401);
    echo json_encode(['success'=>false,'message'=>'Invalid or expired token']);
    exit;
}

if (!function_exists('requireRole')) {
    function requireRole(array $allowedRoles): void {
        $role = (string) ($GLOBALS['AUTH_ROLE'] ?? '');
        if (!in_array($role, $allowedRoles, true)) {
            http_response_code(403);
            echo json_encode(['success' => false, 'message' => 'Forbidden: insufficient role permissions']);
            exit;
        }
    }
}
