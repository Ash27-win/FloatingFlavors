<?php
require_once "config.php";
header("Content-Type: application/json");

try {
    $stmt = $pdo->query("DESCRIBE delivery_profiles");
    $columns = $stmt->fetchAll(PDO::FETCH_ASSOC);
    echo json_encode(['success' => true, 'columns' => $columns]);
} catch (PDOException $e) {
    echo json_encode(['success' => false, 'error' => $e->getMessage()]);
}
?>
