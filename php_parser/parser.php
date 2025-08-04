<?php

/**
 * PHP Parser Wrapper for Python CodeRAG System
 * 
 * This script wraps the existing PHPCodeAnalyzer to provide a command-line
 * interface that can be called from Python via subprocess.
 */

require_once __DIR__ . '/../vendor/autoload.php';

use CodeRAG\Parser\PHPCodeAnalyzer;

class ParserWrapper
{
    private PHPCodeAnalyzer $analyzer;
    
    public function __construct()
    {
        $this->analyzer = new PHPCodeAnalyzer();
    }
    
    public function run(): void
    {
        $args = $_SERVER['argv'];
        
        if (count($args) < 2) {
            $this->outputError("Usage: php parser.php <directory|--single-file file> [options_file]");
            exit(1);
        }
        
        try {
            if ($args[1] === '--info') {
                $this->outputInfo();
                return;
            }
            
            if ($args[1] === '--single-file') {
                if (count($args) < 3) {
                    $this->outputError("Single file mode requires file path");
                    exit(1);
                }
                $this->analyzeSingleFile($args[2]);
                return;
            }
            
            // Directory analysis mode
            $directory = $args[1];
            $optionsFile = $args[2] ?? null;
            
            $this->analyzeDirectory($directory, $optionsFile);
            
        } catch (Exception $e) {
            $this->outputError($e->getMessage());
            exit(1);
        }
    }
    
    private function analyzeDirectory(string $directory, ?string $optionsFile): void
    {
        if (!is_dir($directory)) {
            throw new Exception("Directory not found: {$directory}");
        }
        
        // Load options if provided
        $options = [];
        if ($optionsFile && file_exists($optionsFile)) {
            $optionsData = file_get_contents($optionsFile);
            $options = json_decode($optionsData, true) ?? [];
        }
        
        // Analyze directory with options
        $result = $this->analyzer->analyzeDirectory($directory, $options);
        
        // Convert to the format expected by Python
        $output = [
            'entities' => array_values($result['entities']),
            'relationships' => $result['relationships'],
            'files_processed' => count($this->getProcessedFiles($result['entities'])),
            'processing_time' => microtime(true) - $_SERVER['REQUEST_TIME_FLOAT']
        ];
        
        $this->outputJson($output);
    }
    
    private function analyzeSingleFile(string $filePath): void
    {
        if (!file_exists($filePath)) {
            throw new Exception("File not found: {$filePath}");
        }
        
        $this->analyzer->reset();
        $this->analyzer->analyzeFile($filePath);
        
        $entities = $this->analyzer->getEntities();
        $relationships = $this->analyzer->getRelationships();
        
        $output = [
            'entities' => array_values($entities),
            'relationships' => $relationships,
            'files_processed' => 1,
            'processing_time' => microtime(true) - $_SERVER['REQUEST_TIME_FLOAT']
        ];
        
        $this->outputJson($output);
    }
    
    private function getProcessedFiles(array $entities): array
    {
        $files = [];
        foreach ($entities as $entity) {
            if (isset($entity['file']) && !in_array($entity['file'], $files)) {
                $files[] = $entity['file'];
            }
        }
        return $files;
    }
    
    private function outputInfo(): void
    {
        $info = [
            'name' => 'CodeRAG PHP Parser',
            'version' => '2.0.0',
            'php_version' => PHP_VERSION,
            'supported_features' => [
                'classes',
                'interfaces', 
                'traits',
                'methods',
                'functions',
                'properties',
                'inheritance',
                'implementations',
                'method_calls',
                'namespaces'
            ],
            'supported_php_versions' => ['7.4+', '8.0+', '8.1+', '8.2+', '8.3+']
        ];
        
        $this->outputJson($info);
    }
    
    private function outputJson(array $data): void
    {
        echo json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);
    }
    
    private function outputError(string $message): void
    {
        fwrite(STDERR, "Error: {$message}\n");
    }
}

// Run the parser wrapper
$wrapper = new ParserWrapper();
$wrapper->run();