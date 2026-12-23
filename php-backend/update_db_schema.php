<?php
require 'config.php';

try {
    $sql = "
    ALTER TABLE delivery_profiles 
    ADD COLUMN IF NOT EXISTS model_name VARCHAR(100) DEFAULT '',
    ADD COLUMN IF NOT EXISTS registration_year VARCHAR(4) DEFAULT '',
    ADD COLUMN IF NOT EXISTS insurance_expiry_date DATE NULL;
    ";
    
    $pdo->exec($sql);
    echo "Database sync complete: Vehicle columns added to 'delivery_profiles'.\n";
    
} catch (PDOException $e) {
    die("Schema update failed: " . $e->getMessage() . "\n");
}
?>
