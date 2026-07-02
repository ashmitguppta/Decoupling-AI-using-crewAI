from crewai import  LLM, Agent, Task, Crew
import os
from dotenv import load_dotenv
load_dotenv()
#from crewai.llm import LLM

# llm = LLM(
#     model="gpt-4o-mini",
#     api_key=os.getenv("OPENAI_API_KEY")
# )

# --- Define Agents ---
researcher = Agent(
    role="Researcher",
    goal="Find clear and accurate information",
    backstory="You are good at searching and summarizing information.",
    # llm=llm,
    verbose=False
)

writer = Agent(
    role="Writer",
    goal="Explain concepts in simple language",
    backstory="You write easy-to-understand content for beginners.",
    #llm=llm,
    verbose=False
)

# --- Define Tasks ---
research_task = Task(
    description="Research what CrewAI is and its main benefits.",
    expected_output="A short bullet-point summary about CrewAI.",
    agent=researcher
)

writing_task = Task(
    description="Write a simple explanation of CrewAI for beginners.",
    expected_output="A short paragraph explaining CrewAI.",
    agent=writer
)

# --- Create Crew ---
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, writing_task],
    verbose=False
)

# --- Run the Crew ---
result = crew.kickoff()
print(result)
