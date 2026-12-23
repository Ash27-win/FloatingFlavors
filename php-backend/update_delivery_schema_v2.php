<?php
require_once "config.php";

try {
    echo "--- CREATING delivery_profiles TABLE ---\n";
    
    // Create Table
    $sql = "CREATE TABLE IF NOT EXISTS delivery_profiles (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL UNIQUE,
        tier VARCHAR(20) DEFAULT 'Silver',
        rating DECIMAL(3,2) DEFAULT 5.00,
        vehicle_type VARCHAR(50),
        vehicle_number VARCHAR(20),
        is_verified TINYINT(1) DEFAULT 0,
        total_deliveries INT DEFAULT 0,
        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )";
    $pdo->exec($sql);
    echo "Table 'delivery_profiles' created/verified.\n";

    echo "\n--- SEEDING USER 4 ---\n";
    // Insert or Update profile for User 4
    $stmt = $pdo->prepare("
        INSERT INTO delivery_profiles (user_id, tier, rating, vehicle_type, vehicle_number, is_verified, total_deliveries)
        VALUES (4, 'Platinum', 4.98, 'Bike', 'TN-05-AB-1234', 1, 1250)
        ON DUPLICATE KEY UPDATE 
            tier='Platinum', 
            rating=4.98, 
            vehicle_type='Bike', 
            vehicle_number='TN-05-AB-1234', 
            is_verified=1
    ");
    $stmt->execute();
    echo "User 4 Delivery Profile Updated.\n";

    // Verify
    $stmt = $pdo->query("SELECT * FROM delivery_profiles WHERE user_id = 4");
    print_r($stmt->fetch(PDO::FETCH_ASSOC));

} catch (PDOException $e) {
    echo "Error: " . $e->getMessage();
}
?>
