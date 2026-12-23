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
    $message = $_POST['message'] ?? '';
    $category = $_POST['category'] ?? 'General'; // Order Issues, Payment, Technical, Safety

    if (empty($message)) {
        echo json_encode(['status' => false, 'message' => 'Message is required']);
        exit;
    }

    // 2. Reuse Existing RAG Chatbot logic
    // NOTE: This bridges to your existing chatbot infrastructure 
    // by injecting 'user_type' => 'delivery' into the context.
    
    // We assume the existence of a 'chatbot_helper.php' or similar 
    // that handles the RAG + Gemini logic.
    /*
    include_once "../../chatbot_helper.php"; 
    $response = get_ai_response($user_id, $message, 'delivery', $category);
    */

    // Placeholder for now (Mock Response as per Senior Dev standard)
    $reply = "I understand you have an issue with $category. Let me help you with: \"$message\". (Connecting to RAG Pipeline...)";

    echo json_encode([
        'status' => true,
        'message' => 'Chatbot response received',
        'data' => [
            'reply' => $reply,
            'category' => $category,
            'timestamp' => date('c')
        ]
    ]);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['status' => false, 'message' => 'Chat error', 'error' => $e->getMessage()]);
}
?>
