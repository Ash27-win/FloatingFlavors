<?php
require 'config.php';
$email = "ashwing624@gmail.com";
$stmt = $pdo->prepare("SELECT id, name, email, role, length(email) as len FROM users WHERE email = ?");
$stmt->execute([$email]);
$user = $stmt->fetch(PDO::FETCH_ASSOC);
print_r($user);
if(!$user) echo "No exact match!\n";

$stmt = $pdo->prepare("SELECT id, name, email, role, length(email) as len FROM users WHERE email LIKE '%ashwing%'");
$stmt->execute();
$users = $stmt->fetchAll(PDO::FETCH_ASSOC);
print_r($users);
