<?php
require_once "config.php";

try {
    echo "--- ADDING profile_image to delivery_profiles ---\n";
    $pdo->exec("ALTER TABLE delivery_profiles ADD COLUMN IF NOT EXISTS profile_image VARCHAR(255)");
    echo "Column 'profile_image' added/verified.\n";

    // Update User 4 with a placeholder image if needed
    $stmt = $pdo->prepare("UPDATE delivery_profiles SET profile_image = 'uploads/profiles/delivery_default.png' WHERE user_id = 4 AND profile_image IS NULL");
    $stmt->execute();
    echo "User 4 profile_image updated.\n";

} catch (PDOException $e) {
    echo "Error: " . $e->getMessage();
}
?>
