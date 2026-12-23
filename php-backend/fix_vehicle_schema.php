<?php
require_once "config.php";

try {
    echo "--- FIXING delivery_profiles TABLE SCHEMA ---\n";
    
    // List of columns to check/add
    $columns = [
        'model_name' => "VARCHAR(100)",
        'registration_year' => "VARCHAR(20)",
        'insurance_expiry_date' => "DATE",
        'vehicle_image' => "VARCHAR(255)",
        'phone' => "VARCHAR(20)",
        'emergency_contact' => "VARCHAR(20)"
    ];

    foreach ($columns as $name => $type) {
        $check = $pdo->query("SHOW COLUMNS FROM delivery_profiles LIKE '$name'");
        if ($check->rowCount() == 0) {
            echo "Adding column: $name ($type)...\n";
            $pdo->exec("ALTER TABLE delivery_profiles ADD COLUMN $name $type");
        } else {
            echo "Column '$name' already exists.\n";
        }
    }

    echo "\nSchema update complete.\n";

} catch (PDOException $e) {
    echo "Error: " . $e->getMessage();
}
?>
