# fixer.py

import re


def has_return_statement(lines):
    """
    Check whether code already contains a valid return statement.
    Ignores comments and strings.
    """

    for line in lines:

        stripped = line.strip()

        # Ignore comments
        if stripped.startswith("//"):
            continue

        # Match:
        # return x;
        # return 0;
        # return a+b;
        if re.match(r"^return\b", stripped):
            return True

    return False


def fix_code(source: str, issues: list) -> str:
    """
    Automatically fixes simple code issues.

    Supported fixes:
    --------------------------------
    1. Missing semicolon
    2. Division by zero
    3. Missing return statement
    4. Undeclared variables
    """

    # Split source into lines
    lines = source.split('\n')

    # Track warnings/errors
    has_return_issue = False

    declared_variables = set()

    # ----------------------------------------
    # Detect already declared variables
    # ----------------------------------------
    declaration_pattern = re.compile(
        r"\b(int|float|double|char|long|short)\s+([a-zA-Z_]\w*)"
    )

    for line in lines:

        matches = declaration_pattern.findall(line)

        for _, var in matches:
            declared_variables.add(var)

    # ----------------------------------------
    # Process issues
    # ----------------------------------------
    for issue in issues:

        code = issue.get("code")
        line_no = issue.get("line", 0) - 1

        # Skip invalid line
        if line_no < 0 or line_no >= len(lines):
            continue

        line = lines[line_no].rstrip()

        # ========================================
        # FIX 1: Missing semicolon
        # ========================================
        if code in ["E_PARSE", "E_SYNTAX"]:

            if (
                line
                and not line.endswith(';')
                and not line.endswith('{')
                and not line.endswith('}')
                and not line.startswith('#')
                and not line.strip().startswith("//")
            ):
                lines[line_no] = line + ';'

        # ========================================
        # FIX 2: Division by zero
        # ========================================
        if code == "E_DIV_ZERO":

            lines[line_no] = (
                line.replace("/ 0", "/ 1")
                    .replace("/0", "/1")
            )

        # ========================================
        # FIX 3: Missing return
        # ========================================
        if code == "W_MISSING_RETURN":
            has_return_issue = True

        # ========================================
        # FIX 4: Undeclared variable
        # ========================================
        if code == "E_UNDECLARED":

            symbol = issue.get("symbol")

            if symbol and symbol not in declared_variables:

                # Add declaration at top
                lines.insert(0, f"int {symbol} = 0;")

                declared_variables.add(symbol)

    # ----------------------------------------
    # Add return statement ONLY if needed
    # ----------------------------------------
    already_has_return = has_return_statement(lines)

    if has_return_issue and not already_has_return:

        # Insert before last }
        for i in range(len(lines) - 1, -1, -1):

            if lines[i].strip() == "}":

                lines.insert(i, "    return 0;")
                break

    # ----------------------------------------
    # Rebuild source
    # ----------------------------------------
    return "\n".join(lines)