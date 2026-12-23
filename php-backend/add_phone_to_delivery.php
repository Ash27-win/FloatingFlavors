<?php
require_once "config.php";

try {
    echo "--- ADDING phone to delivery_profiles ---\n";
    $pdo->exec("ALTER TABLE delivery_profiles ADD COLUMN IF NOT EXISTS phone VARCHAR(20)");
    echo "Column 'phone' added/verified.\n";

    // Update User 4 with a placeholder phone
    $stmt = $pdo->prepare("UPDATE delivery_profiles SET phone = '9876543210' WHERE user_id = 4 AND (phone IS NULL OR phone = '')");
    $stmt->execute();
    echo "User 4 phone updated.\n";

} catch (PDOException $e) {
    echo "Error: " . $e->getMessage();
}
?>
