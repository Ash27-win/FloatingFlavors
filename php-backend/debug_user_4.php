<?php
require_once "config.php";

echo "--- CHECKING USER ID 4 ---\n";
$stmt = $pdo->query("SELECT * FROM users WHERE id = 4");
print_r($stmt->fetch(PDO::FETCH_ASSOC));

echo "\n--- CHECKING PROFILE FOR USER ID 4 ---\n";
$stmt = $pdo->query("SELECT * FROM user_profiles WHERE user_id = 4");
print_r($stmt->fetch(PDO::FETCH_ASSOC));

echo "\n--- CHECKING DELIVERY_PARTNERS TABLE COUNT ---\n";
$stmt = $pdo->query("SELECT COUNT(*) as count FROM delivery_partners");
print_r($stmt->fetch(PDO::FETCH_ASSOC));
?>
