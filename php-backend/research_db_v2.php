<?php
require 'config.php';
$tables = ['users', 'delivery_profiles', 'delivery_documents'];
foreach ($tables as $t) {
    echo "--- $t SCHEMA ---\n";
    $stmt = $pdo->query("DESCRIBE $t");
    print_r($stmt->fetchAll(PDO::FETCH_ASSOC));
}
?>
