<?php
require_once "config.php";
echo "--- delivery_person ---\n";
try {
    $stmt = $pdo->query("DESCRIBE delivery_person");
    print_r($stmt->fetchAll(PDO::FETCH_ASSOC));
    
    echo "\n--- COUNT ---\n";
    $stmt = $pdo->query("SELECT COUNT(*) FROM delivery_person");
    print_r($stmt->fetch(PDO::FETCH_ASSOC));
} catch (PDOException $e) {
    echo "Error: " . $e->getMessage();
}
?>
