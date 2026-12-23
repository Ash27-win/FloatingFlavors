<?php
require_once "config.php";

try {
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    $pdo->exec("ALTER TABLE orders ADD COLUMN reject_reason VARCHAR(255) NULL");
    echo "Column 'reject_reason' added successfully.";
} catch (PDOException $e) {
    if (strpos($e->getMessage(), 'Duplicate column name') !== false) {
        echo "Column 'reject_reason' already exists.";
    } else {
        echo "Error adding column: " . $e->getMessage();
    }
}
?>
