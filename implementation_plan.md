# Implementation Plan - Premium CodeScope Analyzer GUI

This plan outlines the steps to transform the current basic Streamlit app into a high-end, production-quality static analysis dashboard.

## User Review Required

> [!IMPORTANT]
> - **Code Highlighting**: Standard Streamlit `st.code` does not support per-line background highlighting. I will implement a "Side-by-Side Annotator" or an "Annotated Code List" to clearly mark lines with issues.
> - **Symbol Table**: I will modify the core `StaticAnalyzer` to collect symbols across all scopes so they can be displayed in a unified table.

## Proposed Changes

### [Component] Core Analyzer Refactoring

#### [MODIFY] [analyzer.py](file:///c:/Users/acer/Downloads/compilerzip/compiler/analyzer.py)
- Update `AnalysisResult` class to include a `symbols` list.
- Modify `StaticAnalyzer` to maintain a global list of all symbols encountered across all scopes (to avoid data loss when scopes are popped).

#### [MODIFY] [main.py](file:///c:/Users/acer/Downloads/compilerzip/compiler/main.py)
- Add `analyze_code_structured(source: str)`:
    - Measures execution time.
    - Runs the analyzer.
    - Aggregates issues, metrics, and symbols.
    - Generates "Smart Suggestions" based on issue codes.
    - Returns a serializable dictionary.

---

### [Component] Premium Streamlit Frontend

#### [MODIFY] [app.py](file:///c:/Users/acer/Downloads/compilerzip/compiler/app.py)
- **Styling**: Inject custom CSS for cards, gradients, and dark-mode optimization.
- **Sidebar**: Implement persistent state for file uploads and control buttons.
- **Main Layout**:
    - **Tab 1: Code Viewer**: Display source code with visual markers for errors/warnings.
    - **Tab 2: Errors/Warnings**: List issues with severity badges and filters.
    - **Tab 3: Metrics**: Interactive charts (Cyclomatic Complexity per function) and metric cards.
    - **Tab 4: Symbol Table**: Searchable dataframe of variables, types, and scopes.
    - **Tab 5: Suggestions**: AI-like refactoring tips derived from static analysis.
- **Export System**: Add functionality to download reports in JSON or TXT format.
- **Feedback**: Integrate `st.toast` and `st.spinner` for a responsive feel.

## Open Questions

- Should "Clear Results" also reset the file uploader state, or just the analysis output?
- Is there a specific chart type preferred for the cyclomatic complexity (e.g., Bar Chart vs. Radar Chart)? I'll default to Bar Chart.

## Verification Plan

### Automated Tests
- Run `analyze_code_structured` with a sample `.c` file and verify the output dictionary structure.

### Manual Verification
- Deploy the app locally and test the full user flow: Upload -> Analyze -> View Tabs -> Export results.
- Verify that performance metrics correctly reflect the processing time.
- Check responsive behavior of the UI.
