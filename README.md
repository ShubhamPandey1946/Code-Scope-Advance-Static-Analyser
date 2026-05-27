# Code Scope - Advanced Static Analyzer

A powerful static analysis tool for C code that detects errors, vulnerabilities, and code quality issues through advanced semantic analysis and symbol table management.

## Features

### Core Analysis
- **Lexical Analysis**: Tokenizes C source code using a comprehensive lexer
- **Syntax Parsing**: Builds Abstract Syntax Trees (AST) to understand code structure
- **Symbol Table Management**: Tracks variables, functions, and their scopes
- **Error Detection**: Identifies syntax errors, semantic issues, and code quality problems
- **Metrics Calculation**: Computes cyclomatic complexity, code density, and other metrics

### Issue Detection
- Missing semicolons and syntax errors
- Duplicate function definitions
- Type mismatches and undeclared variables
- Scope-related issues
- Code quality metrics

### Web Dashboard
- **Interactive Streamlit Interface**: User-friendly analysis dashboard
- **Code Viewer**: Display source code with issue highlights
- **Error/Warning List**: Categorized issues with severity indicators
- **Metrics Panel**: Visual representation of code complexity
- **Symbol Table**: Browse all detected symbols and their scopes
- **Smart Suggestions**: Refactoring recommendations
- **Export Reports**: Download analysis results in JSON/TXT format

## Project Structure

```
compiler/
├── app.py                    # Streamlit web interface
├── analyzer.py              # Core static analysis engine
├── ast_nodes.py             # AST node definitions
├── lexer.py                 # Tokenization (lexical analysis)
├── parser.py                # Syntax parsing
├── symbol_table.py          # Symbol table management
├── main.py                  # Main analysis orchestration
├── metrics.py               # Code metrics calculation
├── reporter.py              # Result reporting
├── fixer.py                 # Code fixing suggestions
├── get-pip.py               # Pip installer
├── implementation_plan.md   # Detailed implementation roadmap
├── sample_programs/         # Test C programs
│   ├── clean.c
│   ├── duplicate_function.c
│   ├── example_errors.c
│   └── semicol.c
└── README.md                # This file
```

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ShubhamPandey1946/Code-Scope-Advance-Static-Analyser.git
   cd Code-Scope-Advance-Static-Analyser
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   Or install individually:
   ```bash
   pip install streamlit pandas matplotlib
   ```

## Usage

### Web Dashboard (Recommended)

1. **Start the Streamlit app**:
   ```bash
   streamlit run app.py
   ```

2. **Access the interface**:
   - Opens at `http://localhost:8501`
   - Upload C source files to analyze
   - View results in organized tabs

### Command Line

1. **Analyze a file**:
   ```python
   from main import analyze_code_structured
   
   with open('sample.c', 'r') as f:
       code = f.read()
   
   results = analyze_code_structured(code)
   print(results)
   ```

2. **View the output**:
   - Issues with line numbers and severity
   - Symbol table
   - Code metrics
   - Suggested fixes

## Core Components

### Lexer (`lexer.py`)
Converts source code into tokens for parsing.

### Parser (`parser.py`)
Builds an Abstract Syntax Tree (AST) from tokens.

### AST Nodes (`ast_nodes.py`)
Defines all node types in the syntax tree.

### Analyzer (`analyzer.py`)
Main analysis engine that:
- Walks the AST
- Tracks symbols and scopes
- Detects errors and issues
- Calculates metrics

### Symbol Table (`symbol_table.py`)
Manages variable/function declarations and scope information.

### Metrics (`metrics.py`)
Calculates code quality metrics including cyclomatic complexity.

### Main (`main.py`)
Orchestrates the analysis pipeline with `analyze_code_structured()`.

### Reporter (`reporter.py`)
Formats and presents analysis results.

### Fixer (`fixer.py`)
Suggests fixes and improvements for detected issues.

## Sample Programs

Test the analyzer with included sample C programs:
- `clean.c` - Valid C code without issues
- `example_errors.c` - Code with various errors for testing
- `semicol.c` - Missing semicolon examples
- `duplicate_function.c` - Duplicate function definitions

```bash
streamlit run app.py
# Upload a sample program to see analysis in action
```

## Analysis Output

### Issues Detected
Each issue includes:
- **Line Number**: Where the issue occurs
- **Severity**: Error, Warning, or Info
- **Code**: Issue identifier
- **Message**: Description of the problem
- **Suggestion**: Recommended fix

### Metrics Provided
- **Cyclomatic Complexity**: Code flow complexity per function
- **Code Density**: Lines of code statistics
- **Symbol Count**: Total variables and functions
- **Scope Analysis**: Function nesting levels

### Symbol Information
For each symbol:
- **Name**: Variable or function name
- **Type**: Data type or function signature
- **Scope**: Where it's accessible
- **Line**: Declaration line number
- **Category**: Variable, Function, or Type

## Configuration

Modify `analyzer.py` to customize:
- Error/warning sensitivity
- Analysis rules
- Metric thresholds
- Output formatting

## Roadmap

- [ ] Support for more C features (structs, unions, typedefs)
- [ ] Additional code quality metrics
- [ ] Integration with CI/CD pipelines
- [ ] Multi-file project analysis
- [ ] Real-time analysis while typing
- [ ] Custom rule configuration
- [ ] Performance profiling integration

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.

## Author

**Shubham Pandey**
- GitHub: [@ShubhamPandey1946](https://github.com/ShubhamPandey1946)

## Support

For issues, questions, or suggestions:
1. Open an issue on GitHub
2. Check the [Implementation Plan](implementation_plan.md) for development roadmap
3. Review sample programs for usage examples

## Acknowledgments

This project demonstrates advanced static analysis techniques including:
- Lexical analysis and tokenization
- Syntax tree construction and traversal
- Symbol table management
- Semantic analysis
- Code metrics calculation

---

**Version**: 1.0.0  
**Last Updated**: May 2026  
**Status**: Active Development
