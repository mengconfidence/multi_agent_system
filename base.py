import asyncio
from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, Dict, List, Optional, Union
import uuid
from dataclasses import dataclass, field
from datetime import datetime


class AgentType(Enum):
    OPERATIONS = "operations"
    CUSTOMER_SERVICE = "customer_service"
    ANALYTICS = "analytics"
    SCHEDULER = "scheduler"
    MARKETING = "marketing"
    SUPPORT = "support"


class MessageType(Enum):
    TASK_ASSIGNMENT = "task_assignment"
    TASK_COMPLETION = "task_completion"
    TASK_UPDATE = "task_update"
    REQUEST = "request"
    RESPONSE = "response"
    BROADCAST = "broadcast"
    ERROR = "error"


@dataclass
class Message:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str = ""
    receiver_id: str = ""
    message_type: MessageType = MessageType.REQUEST
    content: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    task_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "message_type": self.message_type.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "task_id": self.task_id
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Message":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            sender_id=data.get("sender_id", ""),
            receiver_id=data.get("receiver_id", ""),
            message_type=MessageType(data.get("message_type", "request")),
            content=data.get("content", {}),
            timestamp=datetime.fromisoformat(data.get("timestamp", datetime.now().isoformat())),
            task_id=data.get("task_id")
        )


@dataclass
class Task:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    status: str = "pending"
    priority: str = "medium"
    assignee_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    deadline: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "assignee_id": self.assignee_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "metadata": self.metadata
        }


class Agent(ABC):
    def __init__(self, agent_id: str, agent_type: AgentType, name: str):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.name = name
        self.message_queue: asyncio.Queue[Message] = asyncio.Queue()
        self.is_running = False
        self._task: Optional[asyncio.Task] = None
        self.subscribers: List[str] = []

    @abstractmethod
    async def process_message(self, message: Message) -> Optional[Message]:
        pass

    @abstractmethod
    async def execute_task(self, task: Task) -> Task:
        pass

    async def send_message(self, message: Message):
        message.sender_id = self.agent_id
        await self._dispatch_message(message)

    async def _dispatch_message(self, message: Message):
        from .communication import MessageRouter
        router = await MessageRouter.instance()
        await router.route_message(message)

    async def broadcast(self, content: Dict[str, Any], message_type: MessageType = MessageType.BROADCAST):
        message = Message(
            sender_id=self.agent_id,
            receiver_id="*",
            message_type=message_type,
            content=content
        )
        await self._dispatch_message(message)

    async def run(self):
        self.is_running = True
        while self.is_running:
            try:
                message = await asyncio.wait_for(self.message_queue.get(), timeout=1.0)
                await self._handle_message(message)
            except asyncio.TimeoutError:
                await self.on_idle()
            except Exception as e:
                await self.on_error(e)

    async def _handle_message(self, message: Message):
        try:
            response = await self.process_message(message)
            if response:
                await self.send_message(response)
        except Exception as e:
            error_msg = Message(
                receiver_id=message.sender_id,
                message_type=MessageType.ERROR,
                content={"error": str(e), "original_message_id": message.id}
            )
            await self.send_message(error_msg)

    async def on_idle(self):
        await asyncio.sleep(0.1)

    async def on_error(self, error: Exception):
        print(f"Agent {self.name} error: {error}")

    def start(self):
        if not self._task or self._task.done():
            self._task = asyncio.create_task(self.run())

    def stop(self):
        self.is_running = False
        if self._task:
            self._task.cancel()

    def subscribe(self, agent_id: str):
        if agent_id not in self.subscribers:
            self.subscribers.append(agent_id)

    def unsubscribe(self, agent_id: str):
        if agent_id in self.subscribers:
            self.subscribers.remove(agent_id)

    def __repr__(self):
        return f"{self.name} ({self.agent_type.value}) - {self.agent_id}"