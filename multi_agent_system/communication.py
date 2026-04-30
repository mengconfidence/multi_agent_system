import asyncio
from typing import Dict, Optional, List, Set
from .base import Message, Agent, AgentType, MessageType
import logging


class MessageRouter:
    _instance = None
    _lock = asyncio.Lock()

    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.subscriptions: Dict[str, Set[str]] = {}
        self.logger = logging.getLogger("MessageRouter")

    @classmethod
    async def instance(cls) -> "MessageRouter":
        if cls._instance is None:
            async with cls._lock:
                if cls._instance is None:
                    cls._instance = MessageRouter()
        return cls._instance

    async def register_agent(self, agent: Agent):
        self.agents[agent.agent_id] = agent
        self.subscriptions[agent.agent_id] = set()
        self.logger.info(f"Agent registered: {agent.name} ({agent.agent_id})")

    async def unregister_agent(self, agent_id: str):
        if agent_id in self.agents:
            del self.agents[agent_id]
            del self.subscriptions[agent_id]
            self.logger.info(f"Agent unregistered: {agent_id}")

    async def route_message(self, message: Message):
        if message.receiver_id == "*":
            await self._broadcast(message)
        elif message.receiver_id in self.agents:
            await self._direct_delivery(message)
        else:
            await self._multicast(message)

    async def _direct_delivery(self, message: Message):
        agent = self.agents.get(message.receiver_id)
        if agent:
            await agent.message_queue.put(message)
            self.logger.debug(f"Message routed to {agent.name}")

    async def _broadcast(self, message: Message):
        for agent_id, agent in self.agents.items():
            if agent_id != message.sender_id:
                await agent.message_queue.put(message)
        self.logger.debug(f"Broadcast message from {message.sender_id}")

    async def _multicast(self, message: Message):
        receivers = message.receiver_id.split(",")
        for receiver_id in receivers:
            receiver_id = receiver_id.strip()
            if receiver_id in self.agents:
                await self.agents[receiver_id].message_queue.put(message)

    async def get_agents_by_type(self, agent_type: AgentType) -> List[Agent]:
        return [agent for agent in self.agents.values() if agent.agent_type == agent_type]

    async def get_available_agents(self) -> List[Agent]:
        return list(self.agents.values())


class MessageBus:
    def __init__(self):
        self.topics: Dict[str, Set[str]] = {}
        self.logger = logging.getLogger("MessageBus")

    async def subscribe(self, topic: str, agent_id: str):
        if topic not in self.topics:
            self.topics[topic] = set()
        self.topics[topic].add(agent_id)
        self.logger.debug(f"Agent {agent_id} subscribed to topic {topic}")

    async def unsubscribe(self, topic: str, agent_id: str):
        if topic in self.topics:
            self.topics[topic].discard(agent_id)
            self.logger.debug(f"Agent {agent_id} unsubscribed from topic {topic}")

    async def publish(self, topic: str, message: Message):
        if topic in self.topics:
            message.content["topic"] = topic
            router = await MessageRouter.instance()
            for agent_id in self.topics[topic]:
                message.receiver_id = agent_id
                await router.route_message(message)
            self.logger.debug(f"Message published to topic {topic}")


class CommunicationProtocol:
    @staticmethod
    async def send_request(sender: Agent, receiver_id: str, content: dict, task_id: Optional[str] = None) -> Message:
        message = Message(
            sender_id=sender.agent_id,
            receiver_id=receiver_id,
            message_type=MessageType.REQUEST,
            content=content,
            task_id=task_id
        )
        router = await MessageRouter.instance()
        await router.route_message(message)
        return message

    @staticmethod
    async def send_response(sender: Agent, original_message: Message, content: dict) -> Message:
        message = Message(
            sender_id=sender.agent_id,
            receiver_id=original_message.sender_id,
            message_type=MessageType.RESPONSE,
            content=content,
            task_id=original_message.task_id
        )
        router = await MessageRouter.instance()
        await router.route_message(message)
        return message

    @staticmethod
    async def send_task_assignment(sender: Agent, receiver_id: str, task_id: str, task_details: dict) -> Message:
        message = Message(
            sender_id=sender.agent_id,
            receiver_id=receiver_id,
            message_type=MessageType.TASK_ASSIGNMENT,
            content={"task_id": task_id, **task_details},
            task_id=task_id
        )
        router = await MessageRouter.instance()
        await router.route_message(message)
        return message

    @staticmethod
    async def send_task_completion(sender: Agent, task_id: str, result: dict) -> Message:
        message = Message(
            sender_id=sender.agent_id,
            receiver_id="*",
            message_type=MessageType.TASK_COMPLETION,
            content={"task_id": task_id, "result": result},
            task_id=task_id
        )
        router = await MessageRouter.instance()
        await router.route_message(message)
        return message