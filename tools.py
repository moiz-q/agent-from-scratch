"""
Tools for the autonomous agent.
Enhanced with file operations for research tasks.
"""

import json
import os
from typing import Dict, Any, List


def calculator(operation: str, a, b) -> Dict[str, Any]:
    """Perform basic arithmetic operations."""
    try:
        a = float(a)
        b = float(b)
        
        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            if b == 0:
                return {"success": False, "error": "Cannot divide by zero"}
            result = a / b
        else:
            return {"success": False, "error": f"Unknown operation: {operation}"}
        
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}


def search_docs(query: str, max_results: int = 3) -> Dict[str, Any]:
    """Search through local documents."""
    try:
        docs_dir = "docs"
        
        if not os.path.exists(docs_dir):
            os.makedirs(docs_dir)
            _create_sample_docs(docs_dir)
        
        results = []
        query_lower = query.lower()
        
        for filename in os.listdir(docs_dir):
            if filename.endswith(('.txt', '.md')):
                filepath = os.path.join(docs_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    if query_lower in content.lower():
                        idx = content.lower().find(query_lower)
                        start = max(0, idx - 50)
                        end = min(len(content), idx + 150)
                        snippet = content[start:end].strip()
                        
                        results.append({
                            "filename": filename,
                            "snippet": snippet,
                            "relevance": content.lower().count(query_lower)
                        })
        
        results.sort(key=lambda x: x['relevance'], reverse=True)
        results = results[:max_results]
        
        if not results:
            return {
                "success": True,
                "results": [],
                "message": f"No documents found matching '{query}'"
            }
        
        return {"success": True, "results": results, "count": len(results)}
    
    except Exception as e:
        return {"success": False, "error": str(e)}


def write_file(filename: str, content: str) -> Dict[str, Any]:
    """
    Write content to a file.
    
    Args:
        filename: Name of file to create
        content: Content to write
    
    Returns:
        Success/error dict
    """
    try:
        # Create output directory if it doesn't exist
        output_dir = "output"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {
            "success": True,
            "filepath": filepath,
            "bytes_written": len(content)
        }
    
    except Exception as e:
        return {"success": False, "error": str(e)}


def read_file(filename: str) -> Dict[str, Any]:
    """
    Read content from a file.
    
    Args:
        filename: Name of file to read (in output/ or docs/)
    
    Returns:
        Success/error dict with content
    """
    try:
        # Try output directory first, then docs
        for directory in ["output", "docs"]:
            filepath = os.path.join(directory, filename)
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                return {
                    "success": True,
                    "content": content,
                    "filepath": filepath,
                    "size": len(content)
                }
        
        return {
            "success": False,
            "error": f"File '{filename}' not found in output/ or docs/"
        }
    
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_files(directory: str = "output") -> Dict[str, Any]:
    """
    List files in a directory.
    
    Args:
        directory: Directory to list (output or docs)
    
    Returns:
        Success/error dict with file list
    """
    try:
        if not os.path.exists(directory):
            return {
                "success": True,
                "files": [],
                "message": f"Directory '{directory}' does not exist"
            }
        
        files = [
            f for f in os.listdir(directory)
            if os.path.isfile(os.path.join(directory, f))
        ]
        
        return {
            "success": True,
            "files": files,
            "count": len(files)
        }
    
    except Exception as e:
        return {"success": False, "error": str(e)}


def _create_sample_docs(docs_dir: str):
    """Create sample documents for search testing."""
    
    docs = {
        "python_intro.txt": """Python Programming Language

Python is a high-level, interpreted programming language known for its simplicity and readability. 
It was created by Guido van Rossum and first released in 1991.

Python is widely used in web development, data science, artificial intelligence, automation, and more.
Its extensive standard library and vast ecosystem of third-party packages make it suitable for almost any programming task.

Key features of Python include dynamic typing, automatic memory management, and support for multiple programming paradigms including object-oriented, functional, and procedural programming.""",
        
        "machine_learning.txt": """Machine Learning Basics

Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed.

There are three main types of machine learning:
1. Supervised Learning - Learning from labeled data to make predictions
2. Unsupervised Learning - Finding patterns in unlabeled data
3. Reinforcement Learning - Learning through trial and error with rewards

Popular machine learning frameworks include TensorFlow, PyTorch, and scikit-learn. These tools make it easier to build, train, and deploy machine learning models.

Applications of machine learning include image recognition, natural language processing, recommendation systems, and autonomous vehicles.""",
        
        "web_development.txt": """Web Development Overview

Web development involves building websites and web applications. It typically consists of two main areas:

Frontend Development: The client-side of web applications, dealing with what users see and interact with. Technologies include HTML, CSS, and JavaScript. Popular frameworks include React, Vue.js, and Angular.

Backend Development: The server-side of web applications, handling data storage, business logic, and server configuration. Common languages include Python, JavaScript (Node.js), Java, Ruby, and PHP.

Modern web development often uses full-stack frameworks like Django, Ruby on Rails, and Express.js to speed up development. DevOps practices and cloud platforms like AWS, Azure, and Google Cloud are also essential for deploying and scaling web applications."""
    }
    
    for filename, content in docs.items():
        filepath = os.path.join(docs_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)


# Tool registry
TOOLS = {
    "calculator": {
        "function": calculator,
        "description": "Performs basic arithmetic operations (add, subtract, multiply, divide)",
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["add", "subtract", "multiply", "divide"]
                },
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["operation", "a", "b"]
        }
    },
    "search_docs": {
        "function": search_docs,
        "description": "Search through local documents for information",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "max_results": {"type": "integer", "default": 3}
            },
            "required": ["query"]
        }
    },
    "write_file": {
        "function": write_file,
        "description": "Write content to a file in the output/ directory",
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "content": {"type": "string"}
            },
            "required": ["filename", "content"]
        }
    },
    "read_file": {
        "function": read_file,
        "description": "Read content from a file",
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {"type": "string"}
            },
            "required": ["filename"]
        }
    },
    "list_files": {
        "function": list_files,
        "description": "List files in a directory (output or docs)",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "enum": ["output", "docs"],
                    "default": "output"
                }
            }
        }
    }
}


def get_tool_schemas() -> List[Dict[str, Any]]:
    """Get schemas for all available tools."""
    schemas = []
    for name, tool in TOOLS.items():
        schemas.append({
            "name": name,
            "description": tool["description"],
            "parameters": tool["parameters"]
        })
    return schemas


def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a tool with given arguments."""
    if tool_name not in TOOLS:
        return {
            "success": False,
            "error": f"Tool '{tool_name}' not found. Available: {', '.join(TOOLS.keys())}"
        }
    
    tool = TOOLS[tool_name]
    
    try:
        result = tool["function"](**arguments)
        return result
    except TypeError as e:
        return {"success": False, "error": f"Invalid arguments: {str(e)}"}
    except Exception as e:
        return {"success": False, "error": f"Tool execution failed: {str(e)}"}


if __name__ == "__main__":
    print("Testing tools...\n")
    
    # Test search
    print("1. Search:")
    print(json.dumps(search_docs("Python"), indent=2))
    
    # Test write
    print("\n2. Write file:")
    print(json.dumps(write_file("test.txt", "Hello, World!"), indent=2))
    
    # Test read
    print("\n3. Read file:")
    print(json.dumps(read_file("test.txt"), indent=2))
    
    # Test list
    print("\n4. List files:")
    print(json.dumps(list_files("output"), indent=2))
