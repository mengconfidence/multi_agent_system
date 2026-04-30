import asyncio
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from dataclasses import dataclass, field
import uuid
from datetime import datetime
from .base import Message, Task, AgentType
from .communication import MessageRouter, CommunicationProtocol


class WorkflowStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


class NodeType(Enum):
    START = "start"
    END = "end"
    TASK = "task"
    DECISION = "decision"
    PARALLEL = "parallel"
    JOIN = "join"


@dataclass
class WorkflowNode:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: NodeType = NodeType.TASK
    name: str = ""
    description: str = ""
    agent_type: Optional[AgentType] = None
    action: Optional[str] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    next_nodes: List[str] = field(default_factory=list)
    condition: Optional[str] = None


@dataclass
class Workflow:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    status: WorkflowStatus = WorkflowStatus.DRAFT
    nodes: Dict[str, WorkflowNode] = field(default_factory=dict)
    start_node_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def add_node(self, node: WorkflowNode) -> str:
        self.nodes[node.id] = node
        if node.type == NodeType.START and not self.start_node_id:
            self.start_node_id = node.id
        return node.id

    def get_node(self, node_id: str) -> Optional[WorkflowNode]:
        return self.nodes.get(node_id)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "status": self.status.value,
            "nodes": {k: {
                "id": v.id,
                "type": v.type.value,
                "name": v.name,
                "description": v.description,
                "agent_type": v.agent_type.value if v.agent_type else None,
                "action": v.action,
                "parameters": v.parameters,
                "next_nodes": v.next_nodes,
                "condition": v.condition
            } for k, v in self.nodes.items()},
            "start_node_id": self.start_node_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


class WorkflowEngine:
    def __init__(self):
        self.workflows: Dict[str, Workflow] = {}
        self.running_instances: Dict[str, "WorkflowInstance"] = {}
        self.logger = __import__("logging").getLogger("WorkflowEngine")

    async def register_workflow(self, workflow: Workflow):
        self.workflows[workflow.id] = workflow
        self.logger.info(f"Workflow registered: {workflow.name}")

    async def unregister_workflow(self, workflow_id: str):
        if workflow_id in self.workflows:
            del self.workflows[workflow_id]
            self.logger.info(f"Workflow unregistered: {workflow_id}")

    async def start_workflow(self, workflow_id: str, initial_data: Dict[str, Any] = None) -> str:
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow {workflow_id} not found")

        workflow = self.workflows[workflow_id]
        if workflow.status != WorkflowStatus.DRAFT:
            workflow.status = WorkflowStatus.ACTIVE

        instance = WorkflowInstance(workflow, initial_data or {})
        self.running_instances[instance.id] = instance

        asyncio.create_task(instance.execute())
        self.logger.info(f"Workflow instance started: {instance.id}")
        return instance.id

    async def stop_workflow(self, instance_id: str):
        if instance_id in self.running_instances:
            instance = self.running_instances[instance_id]
            instance.stop()
            del self.running_instances[instance_id]
            self.logger.info(f"Workflow instance stopped: {instance_id}")

    async def get_workflow_status(self, instance_id: str) -> Optional[Dict[str, Any]]:
        instance = self.running_instances.get(instance_id)
        if instance:
            return instance.get_status()
        return None


class WorkflowInstance:
    def __init__(self, workflow: Workflow, initial_data: Dict[str, Any]):
        self.id = str(uuid.uuid4())
        self.workflow = workflow
        self.data = initial_data.copy()
        self.status = "running"
        self.current_node_id = workflow.start_node_id
        self.completed_nodes: List[str] = []
        self.failed_nodes: List[str] = []
        self._stop_event = asyncio.Event()

    async def execute(self):
        try:
            await self._execute_node(self.current_node_id)
        except Exception as e:
            self.status = "failed"
            self.logger = __import__("logging").getLogger("WorkflowInstance")
            self.logger.error(f"Workflow execution failed: {e}")

    async def _execute_node(self, node_id: str):
        if self._stop_event.is_set():
            self.status = "stopped"
            return

        node = self.workflow.get_node(node_id)
        if not node:
            self.status = "completed"
            return

        self.current_node_id = node_id

        if node.type == NodeType.START:
            await self._execute_next_nodes(node.next_nodes)
        elif node.type == NodeType.END:
            self.status = "completed"
            self.completed_nodes.append(node_id)
        elif node.type == NodeType.TASK:
            await self._execute_task_node(node)
        elif node.type == NodeType.DECISION:
            await self._execute_decision_node(node)
        elif node.type == NodeType.PARALLEL:
            await self._execute_parallel_node(node)
        elif node.type == NodeType.JOIN:
            await self._execute_join_node(node)

        if node_id not in self.completed_nodes:
            self.completed_nodes.append(node_id)

    async def _execute_task_node(self, node: WorkflowNode):
        if node.agent_type:
            agents = await MessageRouter.instance().get_agents_by_type(node.agent_type)
            if agents:
                target_agent = agents[0]
                task = Task(
                    name=node.name,
                    description=node.description,
                    priority="high"
                )
                task.assignee_id = target_agent.agent_id

                await CommunicationProtocol.send_task_assignment(
                    target_agent,
                    target_agent.agent_id,
                    task.id,
                    {"task": task.to_dict(), "action": node.action, "parameters": node.parameters}
                )

                await asyncio.sleep(3)
                self.data[node.id] = {"status": "completed", "node_id": node.id}

        await self._execute_next_nodes(node.next_nodes)

    async def _execute_decision_node(self, node: WorkflowNode):
        next_node_id = node.next_nodes[0] if node.next_nodes else None
        if node.condition and next_node_id:
            try:
                condition_result = eval(node.condition, {}, self.data)
                if condition_result and len(node.next_nodes) > 1:
                    next_node_id = node.next_nodes[1]
            except Exception:
                pass

        if next_node_id:
            await self._execute_node(next_node_id)

    async def _execute_parallel_node(self, node: WorkflowNode):
        tasks = [self._execute_node(next_id) for next_id in node.next_nodes]
        await asyncio.gather(*tasks)

    async def _execute_join_node(self, node: WorkflowNode):
        await self._execute_next_nodes(node.next_nodes)

    async def _execute_next_nodes(self, node_ids: List[str]):
        for next_id in node_ids:
            if next_id not in self.completed_nodes:
                await self._execute_node(next_id)

    def stop(self):
        self._stop_event.set()

    def get_status(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "workflow_id": self.workflow.id,
            "workflow_name": self.workflow.name,
            "status": self.status,
            "current_node_id": self.current_node_id,
            "completed_nodes": self.completed_nodes,
            "failed_nodes": self.failed_nodes,
            "data": self.data
        }


class TaskScheduler:
    def __init__(self):
        self.scheduled_tasks: Dict[str, Dict[str, Any]] = {}
        self._scheduler_task: Optional[asyncio.Task] = None
        self.is_running = False

    async def start(self):
        self.is_running = True
        self._scheduler_task = asyncio.create_task(self._run_scheduler())

    async def stop(self):
        self.is_running = False
        if self._scheduler_task:
            self._scheduler_task.cancel()

    async def _run_scheduler(self):
        while self.is_running:
            now = datetime.now()
            tasks_to_execute = []

            for task_id, task_data in self.scheduled_tasks.items():
                schedule_time = datetime.fromisoformat(task_data["schedule_time"])
                if schedule_time <= now and task_data["status"] == "scheduled":
                    tasks_to_execute.append(task_id)

            for task_id in tasks_to_execute:
                await self._execute_scheduled_task(task_id)

            await asyncio.sleep(1)

    async def _execute_scheduled_task(self, task_id: str):
        task_data = self.scheduled_tasks.get(task_id)
        if task_data:
            task_data["status"] = "executing"
            target_agent_id = task_data.get("target_agent")

            if target_agent_id:
                message = Message(
                    sender_id="scheduler",
                    receiver_id=target_agent_id,
                    message_type=Message.MessageType.TASK_ASSIGNMENT,
                    content={
                        "action": "execute_scheduled_task",
                        "task": task_data
                    },
                    task_id=task_id
                )
                await MessageRouter.instance().route_message(message)

            task_data["status"] = "completed"

    async def schedule_task(self, task_data: Dict[str, Any]) -> str:
        task_id = str(uuid.uuid4())
        self.scheduled_tasks[task_id] = {
            "id": task_id,
            "status": "scheduled",
            **task_data
        }
        return task_id

    async def cancel_task(self, task_id: str):
        if task_id in self.scheduled_tasks:
            self.scheduled_tasks[task_id]["status"] = "cancelled"