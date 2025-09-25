<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

// Path to the JSON file
$jsonFile = 'read.json';

// Function to read JSON data
function readJsonData($file) {
    if (!file_exists($file)) {
        return [];
    }
    
    $content = file_get_contents($file);
    $data = json_decode($content, true);
    
    return is_array($data) ? $data : [];
}

// Function to write JSON data
function writeJsonData($file, $data) {
    $jsonContent = json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);
    return file_put_contents($file, $jsonContent) !== false;
}

// Handle GET request
if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    
    // If no parameters, return current data
    if (empty($_GET['id']) && empty($_GET['name'])) {
        $data = readJsonData($jsonFile);
        echo json_encode([
            'status' => 'success',
            'message' => 'Current data retrieved',
            'data' => $data,
            'count' => count($data)
        ]);
        exit;
    }
    
    // Validate parameters - both id and name are required for creating new records
    if (empty($_GET['id']) || empty($_GET['name'])) {
        echo json_encode([
            'status' => 'error',
            'message' => 'Both "id" and "name" parameters are required'
        ]);
        exit;
    }
    
    $id = trim($_GET['id']);
    $name = trim($_GET['name']);
    
    if (empty($id) || empty($name)) {
        echo json_encode([
            'status' => 'error',
            'message' => 'Both "id" and "name" parameters cannot be empty'
        ]);
        exit;
    }
    
    // Read existing data
    $data = readJsonData($jsonFile);
    
    // Check if ID already exists
    foreach ($data as $item) {
        if (isset($item['id']) && $item['id'] == $id) {
            echo json_encode([
                'status' => 'error',
                'message' => "Record with ID {$id} already exists"
            ]);
            exit;
        }
    }
    
    // Add new record
    $newRecord = [
        'id' => $id,
        'name' => $name,
        'created_at' => date('Y-m-d H:i:s')
    ];
    
    $data[] = $newRecord;
    
    // Write updated data
    if (writeJsonData($jsonFile, $data)) {
        echo json_encode([
            'status' => 'success',
            'message' => "New record created with ID {$id}",
            'data' => [
                'id' => $id,
                'name' => $name
            ],
            'total_records' => count($data)
        ]);
    } else {
        echo json_encode([
            'status' => 'error',
            'message' => 'Failed to write data to file'
        ]);
    }
    
} else {
    echo json_encode([
        'status' => 'error',
        'message' => 'Only GET method is allowed'
    ]);
}
?>
