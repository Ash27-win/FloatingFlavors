<?php
// cron_check_compliance.php
// This file is meant to be run automatically by a Cron Job or Windows Task Scheduler daily.

require_once "config.php";
require_once "send_notification_helper.php";

echo "<h1>Automated Compliance Check Running...</h1>";
echo "Time: " . date('Y-m-d H:i:s') . "<br><br>";

try {
    // 1. Find all Delivery Partners whose insurance is expired or expiring today
    $sql = "SELECT user_id, insurance_expiry_date FROM delivery_profiles 
            WHERE insurance_expiry_date IS NOT NULL 
            AND insurance_expiry_date <= CURDATE()";
    
    $stmt = $pdo->prepare($sql);
    $stmt->execute();
    $expiredPartners = $stmt->fetchAll(PDO::FETCH_ASSOC);

    if (empty($expiredPartners)) {
        echo "<p style='color:green;'>All good! No delivery partners have expired insurance today.</p>";
        exit;
    }

    echo "Found " . count($expiredPartners) . " partner(s) with expired insurance.<br>";

    $notificationsSent = 0;

    foreach ($expiredPartners as $partner) {
        $partnerId = $partner['user_id'];
        
        // 2. SPAM PREVENTION: Check if we already sent them a compliance alert in the last 24 hours
        $testMode = isset($_GET['test_mode']) && $_GET['test_mode'] == '1';

        if (!$testMode) {
            $spamCheckSql = "SELECT id FROM notifications 
                             WHERE recipient_id = ? 
                             AND recipient_role = 'Delivery' 
                             AND type = 'COMPLIANCE_ALERT' 
                             AND created_at >= NOW() - INTERVAL 1 DAY";
                             
            $spamStmt = $pdo->prepare($spamCheckSql);
            $spamStmt->execute([$partnerId]);
            
            if ($spamStmt->rowCount() > 0) {
                echo "Skipping Partner ID $partnerId (Already notified within the last 24 hours).<br>";
                continue; // Skip this partner
            }
        } else {
            echo "<i>Test Mode Active: Bypassing 24-hour anti-spam block...</i><br>";
        }

        // 3. SEND AUTOMATED NOTIFICATION
        $title = "🚨 Action Required: Insurance Expired!";
        $body = "Your vehicle insurance expired on " . $partner['insurance_expiry_date'] . ". Please update your document immediately to continue receiving orders.";
        
        try {
            sendNotification(
                $partnerId, 
                'Delivery', 
                $title, 
                $body, 
                'COMPLIANCE_ALERT', 
                0, 
                ['screen' => 'DeliveryVehicleInfo']
            );
            
            echo "<span style='color:green;'>Successfully pushed alert to Partner ID: $partnerId</span><br>";
            $notificationsSent++;
        } catch (Exception $e) {
            echo "<span style='color:red;'>Failed to push alert to Partner ID: $partnerId. Error: " . $e->getMessage() . "</span><br>";
        }
    }

    echo "<br><b>Cron Job Complete. Total notifications sent: $notificationsSent</b>";

} catch (PDOException $e) {
    echo "<h3 style='color:red;'>Database Error: " . $e->getMessage() . "</h3>";
}
?>
