<?php
require_once "config.php";

try {
    echo "--- UPDATING delivery_documents SCHEMA ---\n";
    // Using a more robust check for MySQL
    $stmt = $pdo->query("SHOW COLUMNS FROM delivery_documents LIKE 'expiry_date'");
    if ($stmt->rowCount() == 0) {
        $pdo->exec("ALTER TABLE delivery_documents ADD COLUMN expiry_date DATE DEFAULT NULL");
        echo "Column 'expiry_date' added.\n";
    } else {
        echo "Column 'expiry_date' already exists.\n";
    }

    // Set a dummy EXPIRED date for testing (e.g., Insurance)
    // We update User 4's Insurance to be expired yesterday
    $stmt = $pdo->prepare("UPDATE delivery_documents SET expiry_date = DATE_ADD(CURRENT_DATE, INTERVAL -5 DAY) WHERE document_type = 'INSURANCE' AND user_id = 4");
    $stmt->execute();
    echo "Test expired date set for User 4 Insurance.\n";

} catch (PDOException $e) {
    echo "Error: " . $e->getMessage();
}
?>
