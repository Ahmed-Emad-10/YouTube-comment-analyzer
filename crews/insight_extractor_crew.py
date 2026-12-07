from crewai import Agent, Crew, LLM, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
import os

_llm = LLM(
    model="nvidia/nemotron-3.5-bolt-e4b",
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY"),
    temperature=0.2,
)

@CrewBase
class InsightExtractorCrew():
    """Crew that extracts insights from positive YouTube comments"""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def insight_extractor_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["insight_extractor_agent"],  # type: ignore[index]
            llm=_llm,
            verbose=True,
        )

    @task
    def topic_insights_task(self) -> Task:
        return Task(
            config=self.tasks_config["topic_insights_task"],  # type: ignore[index]
            agent=self.insight_extractor_agent(),
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Insight Extractor crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )