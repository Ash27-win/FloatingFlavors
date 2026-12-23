<?php
require_once "config.php";
echo "--- TABLES ---\n";
$stmt = $pdo->query("SHOW TABLES");
print_r($stmt->fetchAll(PDO::FETCH_COLUMN));

echo "\n--- user_profiles ---\n";
$stmt = $pdo->query("DESCRIBE user_profiles");
print_r($stmt->fetchAll(PDO::FETCH_ASSOC));
?>
