<?php
// order_payment_helpers.php - Shared helpers for order & booking payment/address/phone lookups

/**
 * Return cached column names for a table (lowercase).
 */
function getTableColumnsCached(PDO $pdo, string $table): array {
    static $cache = [];
    if (isset($cache[$table])) {
        return $cache[$table];
    }
    try {
        $stmt = $pdo->query("SHOW COLUMNS FROM `$table`");
        $cols = $stmt->fetchAll(PDO::FETCH_COLUMN);
        $cache[$table] = array_map('strtolower', $cols ?: []);
    } catch (Exception $e) {
        $cache[$table] = [];
    }
    return $cache[$table];
}

/**
 * Safely fetch payment_method and txn_id for an order from payment_transactions (with row fallback).
 */
function getOrderPaymentInfo(PDO $pdo, int $orderId, array $orderRow = []): array {
    $method = (string) ($orderRow['payment_method'] ?? '');
    $txnId = (string) ($orderRow['txn_id'] ?? $orderRow['transaction_id'] ?? '');

    $cols = getTableColumnsCached($pdo, 'payment_transactions');
    if (in_array('order_id', $cols, true)) {
        $orderCol = in_array('id', $cols, true) ? 'id' : (in_array('created_at', $cols, true) ? 'created_at' : null);
        $orderBy = $orderCol ? " ORDER BY `$orderCol` DESC" : '';
        try {
            $stmt = $pdo->prepare("SELECT * FROM payment_transactions WHERE order_id = ? $orderBy LIMIT 1");
            $stmt->execute([$orderId]);
            $txn = $stmt->fetch(PDO::FETCH_ASSOC);
            if ($txn) {
                if (!empty($txn['payment_method'])) {
                    $method = (string) $txn['payment_method'];
                }
                $foundTxn = $txn['transaction_id'] ?? $txn['txn_id'] ?? $txn['reference_id'] ?? '';
                if ($foundTxn !== '') {
                    $txnId = (string) $foundTxn;
                }
            }
        } catch (Exception $e) {
            // Ignore lookup errors and fall back to order row values
        }
    }

    return [
        'payment_method' => $method,
        'txn_id' => $txnId,
    ];
}

/**
 * Safely fetch payment_method and txn_id for an event booking from payment_transactions.
 */
function getBookingPaymentInfo(PDO $pdo, int $bookingId): array {
    $method = '';
    $txnId = '';

    $cols = getTableColumnsCached($pdo, 'payment_transactions');
    if (in_array('booking_id', $cols, true)) {
        $orderCol = in_array('id', $cols, true) ? 'id' : (in_array('created_at', $cols, true) ? 'created_at' : null);
        $orderBy = $orderCol ? " ORDER BY `$orderCol` DESC" : '';
        try {
            $stmt = $pdo->prepare("SELECT * FROM payment_transactions WHERE booking_id = ? $orderBy LIMIT 1");
            $stmt->execute([$bookingId]);
            $txn = $stmt->fetch(PDO::FETCH_ASSOC);
            if ($txn) {
                $method = (string) ($txn['payment_method'] ?? '');
                $txnId = (string) ($txn['transaction_id'] ?? $txn['txn_id'] ?? $txn['reference_id'] ?? '');
            }
        } catch (Exception $e) {
            // Ignore lookup errors
        }
    }

    return [
        'payment_method' => $method,
        'txn_id' => $txnId,
    ];
}

/**
 * Format an ISO-8601 UTC timestamp and relative time_ago string safely.
 */
function formatOrderTimestamps(?string $createdAtSql): array {
    $now = new DateTime('now', new DateTimeZone('UTC'));
    if (!$createdAtSql) {
        return ['created_at' => $now->format(DateTime::ATOM), 'time_ago' => 'just now'];
    }
    try {
        $dt = new DateTime($createdAtSql, new DateTimeZone('UTC'));
    } catch (Exception $e) {
        return ['created_at' => (string) $createdAtSql, 'time_ago' => 'just now'];
    }

    $diff = max(0, $now->getTimestamp() - $dt->getTimestamp());
    if ($diff < 60) {
        $timeAgo = 'just now';
    } elseif ($diff < 3600) {
        $timeAgo = floor($diff / 60) . ' mins ago';
    } elseif ($diff < 86400) {
        $timeAgo = floor($diff / 3600) . ' hrs ago';
    } else {
        $timeAgo = floor($diff / 86400) . ' days ago';
    }

    return [
        'created_at' => $dt->format(DateTime::ATOM),
        'time_ago' => $timeAgo,
    ];
}
