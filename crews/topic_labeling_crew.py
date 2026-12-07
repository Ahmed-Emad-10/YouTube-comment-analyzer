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
class TopicLabelingCrew():
    """Crew that turns raw topic modeling output into human-readable topic labels"""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def topic_labeling_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["topic_labeling_agent"],  # type: ignore[index]
            llm=_llm,
            verbose=True,
        )

    @task
    def topic_labeling_task(self) -> Task:
        return Task(
            config=self.tasks_config["topic_labeling_task"],  # type: ignore[index]
            agent=self.topic_labeling_agent(),
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Topic Labeling crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )