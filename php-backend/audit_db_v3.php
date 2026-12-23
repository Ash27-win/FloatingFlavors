<?php
require 'config.php';
function desc($t) {
    global $pdo;
    echo "--- $t ---\n";
    try {
        $s = $pdo->query("DESCRIBE $t");
        $cols = $s->fetchAll(PDO::FETCH_ASSOC);
        foreach ($cols as $c) {
            echo "{$c['Field']} ({$c['Type']})\n";
        }
    } catch (Exception $e) {
        echo "Error: " . $e->getMessage() . "\n";
    }
}
desc('users');
desc('delivery_profiles');
desc('delivery_documents');
desc('vehicles');   
?>
