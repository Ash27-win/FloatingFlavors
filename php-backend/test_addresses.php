<?php
require_once "config.php";

$stmt = $pdo->query("
    SELECT o.id, o.customer_name, o.user_address_id, u.label, u.house, u.area, u.is_default
    FROM orders o
    LEFT JOIN user_addresses u ON o.user_address_id = u.id
    ORDER BY o.id DESC LIMIT 5
");
$orders = $stmt->fetchAll(PDO::FETCH_ASSOC);

echo "Last 5 orders:\n";
print_r($orders);

$stmt2 = $pdo->query("SELECT id, label, is_default FROM user_addresses ORDER BY id DESC LIMIT 5");
echo "\nLast 5 addresses:\n";
print_r($stmt2->fetchAll(PDO::FETCH_ASSOC));
