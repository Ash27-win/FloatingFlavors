<?php
require 'config.php';
function check($t) {
    global $pdo;
    echo "\n--- $t ---\n";
    $s = $pdo->query("DESCRIBE $t");
    $rows = $s->fetchAll(PDO::FETCH_ASSOC);
    foreach($rows as $r) echo $r['Field'] . " (" . $r['Type'] . ")\n";
}
check('users');
check('delivery_profiles');
check('delivery_documents');
?>
