<?php
require_once "config.php";

try {
    echo "--- ADDING emergency_contact to delivery_profiles ---\n";
    $pdo->exec("ALTER TABLE delivery_profiles ADD COLUMN IF NOT EXISTS emergency_contact VARCHAR(20)");
    echo "Column 'emergency_contact' added/verified.\n";

    // Update User 4 with a placeholder
    $stmt = $pdo->prepare("UPDATE delivery_profiles SET emergency_contact = '112' WHERE user_id = 4 AND (emergency_contact IS NULL OR emergency_contact = '')");
    $stmt->execute();
    echo "User 4 emergency_contact updated.\n";

} catch (PDOException $e) {
    echo "Error: " . $e->getMessage();
}
?>
