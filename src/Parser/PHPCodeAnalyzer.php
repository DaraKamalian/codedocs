<?php

namespace CodeRAG\Parser;

use PhpParser\Node;
use PhpParser\NodeFinder;
use PhpParser\NodeTraverser;
use PhpParser\NodeVisitorAbstract;
use PhpParser\ParserFactory;
use PhpParser\Node\Stmt\Class_;
use PhpParser\Node\Stmt\ClassMethod;
use PhpParser\Node\Stmt\Function_;
use PhpParser\Node\Stmt\Interface_;
use PhpParser\Node\Stmt\Trait_;
use PhpParser\Node\Stmt\Property;
use PhpParser\Node\Stmt\Use_;
use PhpParser\Node\Stmt\Namespace_;
use PhpParser\Node\Expr\MethodCall;
use PhpParser\Node\Expr\StaticCall;
use PhpParser\Node\Expr\FuncCall;
use PhpParser\Node\Expr\New_;
use Symfony\Component\Finder\Finder;

class PHPCodeAnalyzer
{
    private $parser;
    private $nodeFinder;
    private $entities = [];
    private $relationships = [];
    private $currentFile = '';
    private $currentNamespace = '';

    public function __construct()
    {
        $this->parser = (new ParserFactory())->createForHostVersion();
        $this->nodeFinder = new NodeFinder();
    }

    /**
     * Safely convert a node to string representation
     */
    private function nodeToString($node): ?string
    {
        if ($node === null) {
            return null;
        }
        
        if (method_exists($node, 'toString')) {
            return $node->toString();
        }
        
        if ($node instanceof Node\Name) {
            return $node->toString();
        }
        
        if ($node instanceof Node\Identifier) {
            return $node->name;
        }
        
        if ($node instanceof Node\NullableType) {
            return '?' . $this->nodeToString($node->type);
        }
        
        if ($node instanceof Node\UnionType) {
            $types = array_map([$this, 'nodeToString'], $node->types);
            return implode('|', $types);
        }
        
        if ($node instanceof Node\IntersectionType) {
            $types = array_map([$this, 'nodeToString'], $node->types);
            return implode('&', $types);
        }
        
        // Fallback for other node types
        return (string) $node;
    }

    public function analyzeDirectory(string $directory, array $options = []): array
    {
        $finder = new Finder();
        $finder->files()->name('*.php')->in($directory);

        // Default exclusion patterns for common directories to skip
        $defaultExcludes = [
            'vendor',
            'node_modules',
            '.git',
            'cache',
            'tmp',
            'temp',
            'logs',
            'storage/logs',
            'storage/cache',
            'var/cache',
            'var/log',
            'tests',
            'test'
        ];

        // Apply exclusion patterns
        $excludePatterns = $options['exclude_patterns'] ?? $defaultExcludes;
        foreach ($excludePatterns as $pattern) {
            $finder->exclude($pattern);
        }

        // Apply inclusion patterns if specified
        if (isset($options['include_patterns'])) {
            $finder->name($options['include_patterns']);
        }

        // Limit file size if specified (in MB)
        if (isset($options['max_file_size'])) {
            $maxSize = $options['max_file_size'] * 1024 * 1024; // Convert MB to bytes
            $finder->size('<=' . $maxSize);
        }

        $fileCount = 0;
        $processedFiles = [];
        
        foreach ($finder as $file) {
            $filePath = $file->getRealPath();
            $this->analyzeFile($filePath);
            $processedFiles[] = $filePath;
            $fileCount++;
            
            // Log progress for large directories
            if ($fileCount % 100 === 0) {
                error_log("Processed {$fileCount} files...");
            }
        }

        return [
            'entities' => $this->entities,
            'relationships' => $this->relationships,
            'files_processed' => $fileCount,
            'processed_files' => $processedFiles
        ];
    }

    public function analyzeFile(string $filePath): void
    {
        $this->currentFile = $filePath;
        $code = file_get_contents($filePath);
        
        try {
            $ast = $this->parser->parse($code);
            if ($ast === null) {
                return;
            }

            $this->processAst($ast);
        } catch (\PhpParser\Error $e) {
            // Log parse error but continue
            error_log("Parse error in {$filePath}: " . $e->getMessage());
        }
    }

    private function processAst(array $ast): void
    {
        $traverser = new NodeTraverser();
        $visitor = new CodeAnalysisVisitor($this);
        $traverser->addVisitor($visitor);
        $traverser->traverse($ast);
    }

    public function addEntity(string $type, string $name, array $metadata = []): string
    {
        $id = $this->generateId($type, $name);
        
        $this->entities[$id] = [
            'id' => $id,
            'type' => $type,
            'name' => $name,
            'file' => $this->currentFile,
            'namespace' => $this->currentNamespace,
            'metadata' => $metadata
        ];

        return $id;
    }

    public function addRelationship(string $fromId, string $toId, string $type, array $metadata = []): void
    {
        $this->relationships[] = [
            'from' => $fromId,
            'to' => $toId,
            'type' => $type,
            'metadata' => $metadata
        ];
    }

    public function setCurrentNamespace(string $namespace): void
    {
        $this->currentNamespace = $namespace;
    }

    public function getCurrentNamespace(): string
    {
        return $this->currentNamespace;
    }

    public function getCurrentFile(): string
    {
        return $this->currentFile;
    }

    private function generateId(string $type, string $name): string
    {
        $fullName = $this->currentNamespace ? $this->currentNamespace . '\\' . $name : $name;
        return md5($type . ':' . $fullName . ':' . $this->currentFile);
    }

    public function getEntities(): array
    {
        return $this->entities;
    }

    public function getRelationships(): array
    {
        return $this->relationships;
    }

    public function reset(): void
    {
        $this->entities = [];
        $this->relationships = [];
        $this->currentFile = '';
        $this->currentNamespace = '';
    }
}

class CodeAnalysisVisitor extends NodeVisitorAbstract
{
    private PHPCodeAnalyzer $analyzer;
    private array $classStack = [];

    public function __construct(PHPCodeAnalyzer $analyzer)
    {
        $this->analyzer = $analyzer;
    }

    /**
     * Safely convert a node to string representation
     */
    private function nodeToString($node): ?string
    {
        if ($node === null) {
            return null;
        }
        
        if (method_exists($node, 'toString')) {
            return $node->toString();
        }
        
        if ($node instanceof Node\Name) {
            return $node->toString();
        }
        
        if ($node instanceof Node\Identifier) {
            return $node->name;
        }
        
        if ($node instanceof Node\NullableType) {
            return '?' . $this->nodeToString($node->type);
        }
        
        if ($node instanceof Node\UnionType) {
            $types = array_map([$this, 'nodeToString'], $node->types);
            return implode('|', $types);
        }
        
        if ($node instanceof Node\IntersectionType) {
            $types = array_map([$this, 'nodeToString'], $node->types);
            return implode('&', $types);
        }
        
        // Fallback for other node types
        return (string) $node;
    }

    public function enterNode(Node $node)
    {
        if ($node instanceof Namespace_) {
            $this->analyzer->setCurrentNamespace($node->name ? $this->nodeToString($node->name) : '');
        } elseif ($node instanceof Class_) {
            $this->processClass($node);
        } elseif ($node instanceof Interface_) {
            $this->processInterface($node);
        } elseif ($node instanceof Trait_) {
            $this->processTrait($node);
        } elseif ($node instanceof Function_) {
            $this->processFunction($node);
        } elseif ($node instanceof ClassMethod) {
            $this->processMethod($node);
        } elseif ($node instanceof Property) {
            $this->processProperty($node);
        } elseif ($node instanceof Use_) {
            $this->processUse($node);
        } elseif ($node instanceof MethodCall || $node instanceof StaticCall) {
            $this->processMethodCall($node);
        } elseif ($node instanceof FuncCall) {
            $this->processFunctionCall($node);
        } elseif ($node instanceof New_) {
            $this->processNewInstance($node);
        }
    }

    public function leaveNode(Node $node)
    {
        if ($node instanceof Class_ || $node instanceof Interface_ || $node instanceof Trait_) {
            array_pop($this->classStack);
        }
    }

    private function processClass(Class_ $node): void
    {
        $className = $this->nodeToString($node->name);
        
        // Handle anonymous classes
        if ($className === null) {
            $className = 'AnonymousClass_' . $node->getStartLine();
        }
        
        $classId = $this->analyzer->addEntity('class', $className, [
            'abstract' => $node->isAbstract(),
            'final' => $node->isFinal(),
            'line' => $node->getStartLine(),
            'docComment' => $node->getDocComment()?->getText(),
            'anonymous' => $node->name === null
        ]);

        $this->classStack[] = $classId;

        // Handle inheritance
        if ($node->extends) {
            $parentName = $this->nodeToString($node->extends);
            $parentId = $this->analyzer->addEntity('class', $parentName);
            $this->analyzer->addRelationship($classId, $parentId, 'EXTENDS');
        }

        // Handle interfaces
        foreach ($node->implements as $interface) {
            $interfaceName = $this->nodeToString($interface);
            $interfaceId = $this->analyzer->addEntity('interface', $interfaceName);
            $this->analyzer->addRelationship($classId, $interfaceId, 'IMPLEMENTS');
        }
    }

    private function processInterface(Interface_ $node): void
    {
        $interfaceName = $this->nodeToString($node->name);
        
        // Handle anonymous interfaces
        if ($interfaceName === null) {
            $interfaceName = 'AnonymousInterface_' . $node->getStartLine();
        }
        
        $interfaceId = $this->analyzer->addEntity('interface', $interfaceName, [
            'line' => $node->getStartLine(),
            'docComment' => $node->getDocComment()?->getText(),
            'anonymous' => $node->name === null
        ]);

        $this->classStack[] = $interfaceId;

        // Handle interface inheritance
        foreach ($node->extends as $parent) {
            $parentName = $this->nodeToString($parent);
            $parentId = $this->analyzer->addEntity('interface', $parentName);
            $this->analyzer->addRelationship($interfaceId, $parentId, 'EXTENDS');
        }
    }

    private function processTrait(Trait_ $node): void
    {
        $traitName = $this->nodeToString($node->name);
        
        // Handle anonymous traits
        if ($traitName === null) {
            $traitName = 'AnonymousTrait_' . $node->getStartLine();
        }
        
        $traitId = $this->analyzer->addEntity('trait', $traitName, [
            'line' => $node->getStartLine(),
            'docComment' => $node->getDocComment()?->getText(),
            'anonymous' => $node->name === null
        ]);

        $this->classStack[] = $traitId;
    }

    private function processFunction(Function_ $node): void
    {
        $functionName = $this->nodeToString($node->name);
        
        // Handle anonymous functions
        if ($functionName === null) {
            $functionName = 'AnonymousFunction_' . $node->getStartLine();
        }
        
        $this->analyzer->addEntity('function', $functionName, [
            'parameters' => count($node->params),
            'line' => $node->getStartLine(),
            'returnType' => $this->nodeToString($node->returnType),
            'docComment' => $node->getDocComment()?->getText(),
            'anonymous' => $node->name === null
        ]);
    }

    private function processMethod(ClassMethod $node): void
    {
        if (empty($this->classStack)) {
            return;
        }

        $methodName = $this->nodeToString($node->name);
        
        // Handle anonymous methods (though this is very rare)
        if ($methodName === null) {
            $methodName = 'AnonymousMethod_' . $node->getStartLine();
        }
        
        $classId = end($this->classStack);
        
        $methodId = $this->analyzer->addEntity('method', $methodName, [
            'visibility' => $this->getVisibility($node),
            'static' => $node->isStatic(),
            'abstract' => $node->isAbstract(),
            'final' => $node->isFinal(),
            'parameters' => count($node->params),
            'line' => $node->getStartLine(),
            'returnType' => $this->nodeToString($node->returnType),
            'docComment' => $node->getDocComment()?->getText(),
            'anonymous' => $node->name === null
        ]);

        $this->analyzer->addRelationship($classId, $methodId, 'CONTAINS');
    }

    private function processProperty(Property $node): void
    {
        if (empty($this->classStack)) {
            return;
        }

        $classId = end($this->classStack);
        
        foreach ($node->props as $prop) {
            $propertyName = $this->nodeToString($prop->name);
            
            // Handle anonymous properties (though this is very rare)
            if ($propertyName === null) {
                $propertyName = 'AnonymousProperty_' . $node->getStartLine();
            }
            
            $propertyId = $this->analyzer->addEntity('property', $propertyName, [
                'visibility' => $this->getVisibility($node),
                'static' => $node->isStatic(),
                'line' => $node->getStartLine(),
                'type' => $this->nodeToString($node->type),
                'docComment' => $node->getDocComment()?->getText(),
                'anonymous' => $prop->name === null
            ]);

            $this->analyzer->addRelationship($classId, $propertyId, 'CONTAINS');
        }
    }

    private function processUse(Use_ $node): void
    {
        foreach ($node->uses as $use) {
            $useName = $this->nodeToString($use->name);
            
            // Skip invalid use statements
            if ($useName === null) {
                continue;
            }
            
            $alias = $use->alias ? $this->nodeToString($use->alias) : basename(str_replace('\\', '/', $useName));
            
            $this->analyzer->addEntity('import', $useName, [
                'alias' => $alias,
                'line' => $node->getStartLine()
            ]);
        }
    }

    private function processMethodCall($node): void
    {
        if ($node instanceof MethodCall && $node->name instanceof Node\Identifier) {
            $methodName = $this->nodeToString($node->name);
            // Create relationship for method calls
            // This is simplified - in a full implementation, you'd resolve the target class
        } elseif ($node instanceof StaticCall && $node->name instanceof Node\Identifier) {
            $methodName = $this->nodeToString($node->name);
            $className = $node->class instanceof Node\Name ? $this->nodeToString($node->class) : 'unknown';
            // Create relationship for static calls
        }
    }

    private function processFunctionCall(FuncCall $node): void
    {
        if ($node->name instanceof Node\Name) {
            $functionName = $this->nodeToString($node->name);
            // Create relationship for function calls
        }
    }

    private function processNewInstance(New_ $node): void
    {
        if ($node->class instanceof Node\Name) {
            $className = $this->nodeToString($node->class);
            // Create relationship for instantiation
        }
    }

    private function getVisibility(Node $node): string
    {
        if ($node->isPublic()) return 'public';
        if ($node->isProtected()) return 'protected';
        if ($node->isPrivate()) return 'private';
        return 'public'; // default
    }
}