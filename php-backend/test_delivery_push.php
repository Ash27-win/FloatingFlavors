<?php
// test_delivery_push.php
require_once "config.php";
require_once "send_notification_helper.php";

echo "<h1>Push Notification Tester</h1>";

try {
    // 1. Get the first active Delivery Partner ID from fcm_tokens to ensure we send it to someone who has the app open
    $stmt = $pdo->prepare("SELECT user_id FROM fcm_tokens WHERE role = 'Delivery' ORDER BY last_updated DESC LIMIT 1");
    $stmt->execute();
    $deliveryPartnerId = $stmt->fetchColumn();

    if (!$deliveryPartnerId) {
        echo "<p style='color:red;'>Error: No Delivery Partner FCM tokens found in the database. Make sure you are logged into the Delivery app first!</p>";
        exit;
    }

    echo "<p>Found active Delivery Partner ID: <b>$deliveryPartnerId</b></p>";

    // 2. Send the Notification
    $title = "🚨 Action Required: Insurance Expired!";
    $body = "Your vehicle insurance document is no longer valid. Tap here to update it.";
    $type = "COMPLIANCE_ALERT";

    echo "<p>Sending notification: '$title'...</p>";

    // We use the helper directly for testing
    sendNotification(
        $deliveryPartnerId, 
        'Delivery', 
        $title, 
        $body, 
        $type, 
        0, 
        ['screen' => 'DeliveryVehicleInfo']
    );

    echo "<p style='color:green;'><b>✅ Notification Triggered Successfully!</b></p>";
    echo "<p>Check your phone. If the app is in the background, you should see a banner. If you click it, it should open the Vehicle Info screen.</p>";

} catch (Exception $e) {
    echo "<p style='color:red;'>Failed: " . $e->getMessage() . "</p>";
}
?>
