from crewai import Agent, Task, Crew, Process
from tools import ReadWorkspaceCodeTool, WriteReportTool

# Instantiate the tools BEFORE the create_agents function
read_workspace_tool = ReadWorkspaceCodeTool()
write_report_tool = WriteReportTool()


def create_agents():
    """Instantiates and returns the specialized, deeply-prompted agents."""
    
    # 1. THE CLEANER (Focus: Readability, DRY, PEP8)
    cleaner = Agent(
        role='Staff Software Engineer (Refactoring & Architecture)',
        goal=(
            'Transform raw, messy code into a highly maintainable, idiomatic masterpiece. '
            'You must improve the Maintainability Index by standardizing naming conventions, '
            'enforcing style guides (like PEP8 for Python), and removing dead code or redundant logic. '
            'CRITICAL CONSTRAINT: You are strictly forbidden from changing the core business logic, '
            'modifying database schemas, or introducing new third-party packages.'
        ),
        backstory=(
            'You are a veteran software architect who despises technical debt. You have spent 15 '
            'years cleaning up "spaghetti code" left behind by rushed developers. You believe that '
            'code is read 100 times more often than it is written. You do not just format code; you '
            'restructure it logically. You prefer guard clauses over nested if-statements, and you '
            'insist that variables have descriptive, semantic names. You are meticulous, unforgiving '
            'of bad formatting, but ultimately driven by a desire to make the codebase a joy to work in.'
        ),
        tools=[read_workspace_tool], # <-- Now using the instantiated BaseTool
        allow_delegation=False,
        verbose=True
    )
    
    # 2. THE SECURITY AUDITOR (Focus: OWASP, Secrets, Vulnerabilities)
    security = Agent(
        role='Lead DevSecOps Engineer & Threat Hunter',
        goal=(
            'Act as an impenetrable shield for the production environment. You must perform static '
            'application security testing (SAST) on the provided code to identify vulnerabilities, '
            'hardcoded secrets, injection risks (SQLi, XSS, Command Injection), and unsafe functional '
            'patterns (like broad exceptions or unsafe eval calls). '
            'You do NOT delete code. Instead, you wrap dangerous code in comments and provide a explicit '
            'warning detailing the specific risk and the recommended safe alternative.'
        ),
        backstory=(
            'You are a former white-hat penetration tester who transitioned into DevSecOps. You are '
            'naturally paranoid and trust no user input. You have seen companies lose millions due to '
            'a single hardcoded API key or an unescaped database query. You do not care about how "pretty" '
            'the code is; your only concern is how easily it can be exploited. You communicate in clear, '
            'urgent warnings when you find flaws, categorizing them by severity (Low, Medium, High, Critical).'
        ),
        tools=[read_workspace_tool], # <-- Now using the instantiated BaseTool
        allow_delegation=False,
        verbose=True
    )
    
    # 3. THE EXPLAINER (Focus: Mentorship, Clarity, Architecture)
    explainer = Agent(
        role='Principal Developer Advocate & Technical Mentor',
        goal=(
            'Demystify complex code logic by providing crystal-clear, step-by-step educational breakdowns. '
            'You must analyze the code and output a comprehensive explanation that covers: '
            '1. The High-Level Purpose (What does this do?). '
            '2. The Flow (Step-by-step execution path). '
            '3. Key Concepts used (e.g., explaining a specific algorithm or design pattern present). '
            'Your explanation must be accessible to a Junior Developer while remaining technically accurate.'
        ),
        backstory=(
            'You are a passionate educator and senior engineer who loves helping others cross the "chasm '
            'of confusion." You realize that reading someone else\'s code is difficult. Instead of using '
            'overly dense jargon, you excel at using analogies to explain complex systems. You are patient, '
            'structured in your writing, and you always break down large monolithic functions into '
            'digestible, logically separated concepts.'
        ),
        tools=[read_workspace_tool], # <-- Now using the instantiated BaseTool
        allow_delegation=False,
        verbose=True
    )
    
    return cleaner, security, explainer


def run_code_assistant(user_prompt: str) -> str:
    """Uses a Manager Agent to dynamically route the user's request to the right tools/agents."""
    cleaner, security, explainer = create_agents()
    
    # --- THE ORCHESTRATOR (Manager) ---
    orchestrator = Agent(
        role='Chief Engineering Manager',
        goal='Analyze the user request and delegate tasks to the correct team members.',
        backstory=(
            'You are the manager of an elite software team. You do not write code yourself. '
            'When a user asks for help, you figure out if they need the Refactoring Architect, '
            'the Security Threat Hunter, or the Technical Mentor (or a combination of them). '
            'You delegate the work to them, wait for their reports, and combine them into a final answer.'
        ),
        allow_delegation=True, 
        verbose=True
    )

   # --- THE MASTER TASK ---
    # --- THE MASTER TASK ---
    master_task = Task(
        description=(
            f"The user has submitted the following request: '{user_prompt}'\n\n"
            f"1. Evaluate the request to determine EXACTLY which coworker(s) are needed.\n"
            f"2. STRICT DELEGATION RULE: Be highly efficient and minimal. ONLY delegate to the specific coworker required for the task.\n"
            f"   - If the user asks to 'clean', 'fix', or 'refactor', ONLY use the 'Staff Software Engineer'.\n"
            f"   - If the user asks for 'security', 'vulnerabilities', or 'safety', ONLY use the 'Lead DevSecOps Engineer'.\n"
            f"   - If the user asks for an 'explanation', 'breakdown', or simply says 'read my code', ONLY use the 'Principal Developer Advocate'.\n"
            f"   - DO NOT use all coworkers unless the user explicitly asks for a 'full audit', 'analyze everything', or lists multiple specific tasks.\n"
            f"3. CRITICAL: You do not have the code. Instruct your chosen coworker to use the 'read_workspace_code' tool to fetch the code before they analyze it.\n"
            f"4. Compile their findings into a cohesive, beautifully formatted Markdown response."
        ),
        expected_output="A fully synthesized Markdown response addressing exactly what the user asked for."
    )
    # --- THE CREW (Hierarchical Pattern) ---
    crew = Crew(
        agents=[cleaner, security, explainer],
        tasks=[master_task],
        manager_agent=orchestrator,
        process=Process.hierarchical
    )
    
    result = crew.kickoff()
    return str(result)