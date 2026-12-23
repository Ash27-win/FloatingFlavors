<?php
header("Content-Type: application/json");
require_once __DIR__ . "/config.php";
require_once __DIR__ . "/middleware.php";   // JWT required (was completely unauthenticated)

try {

    // SECURITY: always act on the authenticated user — never trust a client-supplied user_id (IDOR).
    $uid = (int)($GLOBALS['AUTH_USER_ID'] ?? 0);
    if ($uid <= 0) {
        http_response_code(401);
        echo json_encode(['success' => false, 'message' => 'Not authenticated']);
        exit;
    }
    $name = isset($_POST['name']) ? trim($_POST['name']) : null;
    $email = isset($_POST['email']) ? trim($_POST['email']) : null;
    $phone = isset($_POST['phone']) ? trim($_POST['phone']) : null;
    $alt = isset($_POST['alt_phone']) ? trim($_POST['alt_phone']) : null;

    $pincode = isset($_POST['pincode']) ? trim($_POST['pincode']) : null;
    $city = isset($_POST['city']) ? trim($_POST['city']) : null;
    $house = isset($_POST['house']) ? trim($_POST['house']) : null;
    $area = isset($_POST['area']) ? trim($_POST['area']) : null;
    $landmark = isset($_POST['landmark']) ? trim($_POST['landmark']) : null;

    /* ---------- IMAGE (validated upload: MIME whitelist + size cap) ---------- */
    $imgPath = null;
    if (!empty($_FILES['profile_image']['name'])) {
        $tmp = $_FILES['profile_image']['tmp_name'];
        $size = $_FILES['profile_image']['size'] ?? 0;

        if ($size > 2 * 1024 * 1024) {
            throw new Exception("Image must be 2 MB or smaller");
        }

        // Validate actual content type, not the client-provided file name.
        $finfo = new finfo(FILEINFO_MIME_TYPE);
        $mime = $finfo->file($tmp);
        $extByMime = [
            'image/jpeg' => 'jpg',
            'image/png'  => 'png',
            'image/webp' => 'webp',
        ];
        if (!isset($extByMime[$mime])) {
            throw new Exception("Only JPG, PNG or WEBP images are allowed");
        }
        $ext = $extByMime[$mime];

        $dir = __DIR__ . "/uploads/profile/";
        if (!is_dir($dir)) mkdir($dir, 0777, true);

        $file = "profile_{$uid}_" . time() . "." . $ext;

        if (!move_uploaded_file($tmp, $dir . $file)) {
            throw new Exception("Image upload failed");
        }

        $imgPath = "uploads/profile/" . $file;
    }

    /* ---------- USERS (NAME / EMAIL) ---------- */
    $userFields = [];
    $userParams = [];
    
    if ($name !== null && $name !== '') { $userFields[] = "name=?"; $userParams[] = $name; }
    if ($email !== null && $email !== '') { $userFields[] = "email=?"; $userParams[] = $email; }
    
    if (!empty($userFields)) {
        $userParams[] = $uid;
        $sqlUser = "UPDATE users SET " . implode(", ", $userFields) . " WHERE id=?";
        $stmt = $pdo->prepare($sqlUser);
        $stmt->execute($userParams);
    }

    /* ---------- PROFILE ---------- */
    $profileFields = [];
    $profileParams = [];
    
    if ($phone !== null) { $profileFields[] = "phone=?"; $profileParams[] = $phone; }
    if ($alt !== null) { $profileFields[] = "alt_phone=?"; $profileParams[] = $alt; }
    if ($imgPath !== null) { $profileFields[] = "profile_image=?"; $profileParams[] = $imgPath; }
    
    if (!empty($profileFields)) {
        $profileParams[] = $uid;
        $sqlProfile = "UPDATE user_profiles SET " . implode(", ", $profileFields) . " WHERE user_id=?";
        $stmt = $pdo->prepare($sqlProfile);
        $stmt->execute($profileParams);
    }

    /* ---------- ADDRESS ---------- */
    $addrFields = [];
    $addrParams = [];
    
    if ($pincode !== null) { $addrFields[] = "pincode=?"; $addrParams[] = $pincode; }
    if ($city !== null) { $addrFields[] = "city=?"; $addrParams[] = $city; }
    if ($house !== null) { $addrFields[] = "house=?"; $addrParams[] = $house; }
    if ($area !== null) { $addrFields[] = "area=?"; $addrParams[] = $area; }
    if ($landmark !== null) { $addrFields[] = "landmark=?"; $addrParams[] = $landmark; }
    
    if (!empty($addrFields)) {
        $addrParams[] = $uid;
        $sqlAddr = "UPDATE user_addresses SET " . implode(", ", $addrFields) . " WHERE user_id=? AND is_default=1";
        $stmt = $pdo->prepare($sqlAddr);
        $stmt->execute($addrParams);
    }

    echo json_encode([
        "success" => true,
        "message" => "Profile updated successfully",
        "profile_image" => $imgPath
    ]);
    exit;

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => $e->getMessage()
    ]);
    exit;
}