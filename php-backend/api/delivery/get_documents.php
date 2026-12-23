<?php
require_once "../../middleware.php"; // Auth
header("Content-Type: application/json");

// 1. Verify Role
$user_id = $GLOBALS['AUTH_USER_ID'] ?? 0;
$role = $GLOBALS['AUTH_ROLE'] ?? '';

if ($user_id <= 0 || $role !== 'Delivery') {
    http_response_code(403);
    echo json_encode(['success' => false, 'message' => 'Delivery Partner access only']);
    exit;
}

try {
    // 2. Fetch all documents for given user_id
    $sql = "SELECT document_type, document_path, status FROM delivery_documents WHERE user_id = ?";
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$user_id]);
    $docsList = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // 3. Format Response for UI
    $data = [];
    
    // Dynamic URL generation components
    $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
    $host = $_SERVER['HTTP_HOST'];
    $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
    $baseDir = dirname(dirname($scriptDir));
    $baseUrl = $protocol . $host . $baseDir . '/';

    foreach ($docsList as $doc) {
        $path = $doc['document_path'] ?? null;
        $document_url = $path ? $baseUrl . ltrim($path, '/') : null;

        $data[] = [
            'type' => $doc['document_type'],
            'status' => $doc['status'],
            'document_url' => $document_url
        ];
    }

    // Success response (always an array for data)
    echo json_encode([
        'success' => true,
        'data' => $data
    ]);

} catch (PDOException $e) {
    // Avoid exposing raw SQL errors
    http_response_code(500);
    echo json_encode(['success' => false, 'message' => 'Backend data retrieval error']);
}
?>
