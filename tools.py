import os
from crewai.tools import BaseTool

# We define a standard workspace file name that Streamlit and CrewAI will share
WORKSPACE_FILE = "_temp_uploaded_code.py"

# --- TOOL 1: Read Workspace Code ---
class ReadWorkspaceCodeTool(BaseTool):
    name: str = "read_workspace_code"
    description: str = "Reads the source code from the current active workspace file."

    def _run(self, tool_input: str = "") -> str:
        if not os.path.exists(WORKSPACE_FILE):
            return "Error: No code file found in the workspace."
        
        try:
            with open(WORKSPACE_FILE, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {str(e)}"

# --- TOOL 2: Write Report ---
class WriteReportTool(BaseTool):
    name: str = "write_report"
    description: str = "Saves the final agent report to a text file."

    def _run(self, content: str) -> str:
        try:
            with open("latest_report.txt", "w", encoding="utf-8") as f:
                f.write(content)
            return "Report successfully saved."
        except Exception as e:
            return f"Error saving report: {str(e)}"