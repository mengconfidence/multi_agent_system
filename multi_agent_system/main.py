import asyncio
import logging
from typing import List, Dict, Any
from .base import AgentType
from .agents import (
    OperationsAgent,
    CustomerServiceAgent,
    AnalyticsAgent,
    SchedulerAgent,
    MarketingAgent
)
from .communication import MessageRouter
from .workflow import WorkflowEngine, Workflow, WorkflowNode, NodeType
from .config import ConfigManager


class MultiAgentSystem:
    def __init__(self):
        self.config = ConfigManager.instance()
        self.agents: List[Any] = []
        self.message_router = None
        self.workflow_engine = None
        self._setup_logging()

    def _setup_logging(self):
        log_level = self.config.get("system.log_level", "INFO")
        log_format = self.config.get("logging.format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        log_file = self.config.get("logging.file_path", "logs/system.log")

        logging.basicConfig(
            level=getattr(logging, log_level),
            format=log_format,
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger("MultiAgentSystem")

    async def initialize(self):
        self.message_router = await MessageRouter.instance()
        self.workflow_engine = WorkflowEngine()
        await self._create_agents()
        self.logger.info("Multi-Agent System initialized successfully")

    async def _create_agents(self):
        enabled_agents = self.config.get_enabled_agents()
        
        for agent_type in enabled_agents:
            agent = await self._create_agent(agent_type)
            if agent:
                self.agents.append(agent)
                await self.message_router.register_agent(agent)
                agent.start()
                self.logger.info(f"Agent started: {agent.name}")

    async def _create_agent(self, agent_type: str) -> Any:
        agent_config = self.config.get_agent_config(agent_type)
        agent_id = f"agent-{agent_type}-001"
        name = agent_config.get("name", agent_type.replace("_", " ").title())

        if agent_type == "operations":
            return OperationsAgent(agent_id, name)
        elif agent_type == "customer_service":
            return CustomerServiceAgent(agent_id, name)
        elif agent_type == "analytics":
            return AnalyticsAgent(agent_id, name)
        elif agent_type == "scheduler":
            return SchedulerAgent(agent_id, name)
        elif agent_type == "marketing":
            return MarketingAgent(agent_id, name)
        return None

    async def shutdown(self):
        self.logger.info("Shutting down Multi-Agent System...")
        for agent in self.agents:
            agent.stop()
            await self.message_router.unregister_agent(agent.agent_id)
        self.logger.info("Multi-Agent System shutdown complete")

    async def send_message(self, sender_id: str, receiver_id: str, content: Dict[str, Any], message_type: str = "request"):
        from .base import Message, MessageType
        message = Message(
            sender_id=sender_id,
            receiver_id=receiver_id,
            message_type=MessageType(message_type),
            content=content
        )
        await self.message_router.route_message(message)

    async def create_workflow(self, workflow_data: Dict[str, Any]) -> str:
        workflow = Workflow(
            name=workflow_data.get("name", "Unnamed Workflow"),
            description=workflow_data.get("description", "")
        )

        for node_data in workflow_data.get("nodes", []):
            node_type = NodeType(node_data.get("type", "task"))
            agent_type = None
            if node_data.get("agent_type"):
                agent_type = AgentType(node_data["agent_type"])

            node = WorkflowNode(
                type=node_type,
                name=node_data.get("name", ""),
                description=node_data.get("description", ""),
                agent_type=agent_type,
                action=node_data.get("action"),
                parameters=node_data.get("parameters", {}),
                next_nodes=node_data.get("next_nodes", []),
                condition=node_data.get("condition")
            )
            workflow.add_node(node)

        await self.workflow_engine.register_workflow(workflow)
        return workflow.id

    async def start_workflow(self, workflow_id: str, data: Dict[str, Any] = None) -> str:
        return await self.workflow_engine.start_workflow(workflow_id, data)

    async def get_agent_by_type(self, agent_type: AgentType) -> Any:
        agents = await self.message_router.get_agents_by_type(agent_type)
        return agents[0] if agents else None

    def get_agent_status(self) -> List[Dict[str, Any]]:
        status_list = []
        for agent in self.agents:
            status_list.append({
                "id": agent.agent_id,
                "name": agent.name,
                "type": agent.agent_type.value,
                "is_running": agent.is_running,
                "queue_size": agent.message_queue.qsize()
            })
        return status_list


async def main():
    system = MultiAgentSystem()
    await system.initialize()

    try:
        await asyncio.sleep(30)
    finally:
        await system.shutdown()


if __name__ == "__main__":
    asyncio.run(main())