<?php
require_once "config.php";
echo "--- delivery_partners ---\n";
$stmt = $pdo->query("DESCRIBE delivery_partners");
print_r($stmt->fetchAll(PDO::FETCH_ASSOC));
?>
