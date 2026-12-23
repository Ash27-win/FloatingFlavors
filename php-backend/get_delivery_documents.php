<?php
require_once "middleware.php"; // Auth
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
    // 2. Fetch User Documents
    $stmt = $pdo->prepare("SELECT document_type, status, document_path, rejection_reason, uploaded_at FROM delivery_documents WHERE user_id = ?");
    $stmt->execute([$user_id]);
    $docsList = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // 3. Format Response for UI
    // 3. Status Mapping for the 4 UI categories
    $uiCategories = [
        'DRIVER_LICENSE' => ['LICENSE_FRONT', 'LICENSE_BACK'],
        'AADHAAR' => ['AADHAR_FRONT', 'AADHAR_BACK'],
        'VEHICLE_RC' => ['VEHICLE_RC'],
        'VEHICLE_INSURANCE' => ['INSURANCE']
    ];

    $result = [];
    $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
    $host = $_SERVER['HTTP_HOST'];
    $scriptDir = str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])); 
    $baseUrl = $protocol . $host . $scriptDir . '/';

    foreach ($uiCategories as $uiType => $subTypes) {
        // Critical status mapping: RED (Rejected) > ORANGE (Expired/Pending) > GREEN (Verified)
        $categoryDocs = array_filter($docsList, function($d) use ($subTypes) { return in_array($d['document_type'], $subTypes); });
        
        $status = 'NOT_UPLOADED';
        $path = null;
        $rejection = null;
        
        if (!empty($categoryDocs)) {
            $status = 'VERIFIED';
            $today = date('Y-m-d');
            
            foreach ($categoryDocs as $d) {
                // If any part is rejected, category is rejected
                if ($d['status'] === 'REJECTED') { 
                    $status = 'REJECTED'; 
                    $rejection = $d['rejection_reason']; 
                    break; 
                }
                
                // If any part is expired, category is expired
                if (!empty($d['expiry_date']) && $d['expiry_date'] < $today) {
                    $status = 'EXPIRED';
                }
                
                // If pending, and not already rejected/expired, it's pending
                if ($d['status'] === 'PENDING' && $status !== 'EXPIRED' && $status !== 'REJECTED') { 
                    $status = 'PENDING'; 
                }
            }
            
            // Use the first document path for the 'View' button
            $firstDoc = reset($categoryDocs);
            $path = $baseUrl . ltrim($firstDoc['document_path'], '/');
        }

        $result[] = [
            'type' => $uiType,
            'title' => ucwords(strtolower(str_replace('_', ' ', $uiType))),
            'status' => $status,
            'document_url' => $path,
            'rejection_reason' => $rejection
        ];
    }

    echo json_encode([
        'success' => true,
        'documents' => $result
    ]);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['success' => false, 'message' => 'DB Error', 'error' => $e->getMessage()]);
}
?>
