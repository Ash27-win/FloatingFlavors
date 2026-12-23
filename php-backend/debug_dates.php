<?php
require_once "config.php";
$stmt = $pdo->query("SELECT id, status, created_at FROM orders ORDER BY id DESC LIMIT 10");
$rows = $stmt->fetchAll(PDO::FETCH_ASSOC);
print_r($rows);
?>
