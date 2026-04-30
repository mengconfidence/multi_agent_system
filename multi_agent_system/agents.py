import asyncio
import random
from typing import Dict, Any, Optional, List
from .base import Agent, AgentType, Message, Task
from .communication import CommunicationProtocol


class OperationsAgent(Agent):
    def __init__(self, agent_id: str, name: str = "Operations Agent"):
        super().__init__(agent_id, AgentType.OPERATIONS, name)
        self.active_tasks: Dict[str, Task] = {}

    async def process_message(self, message: Message) -> Optional[Message]:
        if message.message_type == Message.MessageType.REQUEST:
            action = message.content.get("action")
            if action == "create_task":
                return await self._handle_create_task(message)
            elif action == "get_task_status":
                return await self._handle_get_task_status(message)
            elif action == "list_tasks":
                return await self._handle_list_tasks(message)
        elif message.message_type == Message.MessageType.TASK_COMPLETION:
            await self._handle_task_completion(message)
        return None

    async def execute_task(self, task: Task) -> Task:
        task.status = "processing"
        await asyncio.sleep(random.uniform(1, 3))
        task.status = "completed"
        task.updated_at = task.created_at.__class__.now()
        return task

    async def _handle_create_task(self, message: Message) -> Message:
        task_data = message.content.get("task", {})
        task = Task(
            name=task_data.get("name", "Unnamed Task"),
            description=task_data.get("description", ""),
            priority=task_data.get("priority", "medium"),
            assignee_id=task_data.get("assignee_id")
        )
        self.active_tasks[task.id] = task
        return CommunicationProtocol.send_response(
            self, message, {"task_id": task.id, "status": "created"}
        )

    async def _handle_get_task_status(self, message: Message) -> Message:
        task_id = message.content.get("task_id")
        task = self.active_tasks.get(task_id)
        if task:
            return CommunicationProtocol.send_response(
                self, message, {"task": task.to_dict()}
            )
        return CommunicationProtocol.send_response(
            self, message, {"error": "Task not found"}
        )

    async def _handle_list_tasks(self, message: Message) -> Message:
        tasks = [task.to_dict() for task in self.active_tasks.values()]
        return CommunicationProtocol.send_response(
            self, message, {"tasks": tasks}
        )

    async def _handle_task_completion(self, message: Message):
        task_id = message.content.get("task_id")
        if task_id in self.active_tasks:
            self.active_tasks[task_id].status = "completed"
            self.active_tasks[task_id].updated_at = self.active_tasks[task_id].created_at.__class__.now()


class CustomerServiceAgent(Agent):
    def __init__(self, agent_id: str, name: str = "Customer Service Agent"):
        super().__init__(agent_id, AgentType.CUSTOMER_SERVICE, name)
        self.tickets: Dict[str, Dict[str, Any]] = {}

    async def process_message(self, message: Message) -> Optional[Message]:
        if message.message_type == Message.MessageType.REQUEST:
            action = message.content.get("action")
            if action == "create_ticket":
                return await self._handle_create_ticket(message)
            elif action == "resolve_ticket":
                return await self._handle_resolve_ticket(message)
            elif action == "get_ticket":
                return await self._handle_get_ticket(message)
        return None

    async def execute_task(self, task: Task) -> Task:
        task.status = "processing"
        await asyncio.sleep(random.uniform(2, 5))
        task.status = "completed"
        task.updated_at = task.created_at.__class__.now()
        return task

    async def _handle_create_ticket(self, message: Message) -> Message:
        ticket_data = message.content.get("ticket", {})
        ticket_id = f"TICKET-{len(self.tickets) + 1:04d}"
        self.tickets[ticket_id] = {
            "id": ticket_id,
            "customer_name": ticket_data.get("customer_name", "Unknown"),
            "issue": ticket_data.get("issue", ""),
            "status": "open",
            "priority": ticket_data.get("priority", "medium")
        }
        await self.broadcast({
            "action": "ticket_created",
            "ticket": self.tickets[ticket_id]
        })
        return CommunicationProtocol.send_response(
            self, message, {"ticket_id": ticket_id, "status": "created"}
        )

    async def _handle_resolve_ticket(self, message: Message) -> Message:
        ticket_id = message.content.get("ticket_id")
        if ticket_id in self.tickets:
            self.tickets[ticket_id]["status"] = "resolved"
            return CommunicationProtocol.send_response(
                self, message, {"ticket_id": ticket_id, "status": "resolved"}
            )
        return CommunicationProtocol.send_response(
            self, message, {"error": "Ticket not found"}
        )

    async def _handle_get_ticket(self, message: Message) -> Message:
        ticket_id = message.content.get("ticket_id")
        ticket = self.tickets.get(ticket_id)
        if ticket:
            return CommunicationProtocol.send_response(self, message, {"ticket": ticket})
        return CommunicationProtocol.send_response(self, message, {"error": "Ticket not found"})


class AnalyticsAgent(Agent):
    def __init__(self, agent_id: str, name: str = "Analytics Agent"):
        super().__init__(agent_id, AgentType.ANALYTICS, name)
        self.metrics: Dict[str, List[Dict[str, Any]]] = {}

    async def process_message(self, message: Message) -> Optional[Message]:
        if message.message_type == Message.MessageType.REQUEST:
            action = message.content.get("action")
            if action == "collect_metric":
                return await self._handle_collect_metric(message)
            elif action == "generate_report":
                return await self._handle_generate_report(message)
            elif action == "get_insights":
                return await self._handle_get_insights(message)
        elif message.message_type == Message.MessageType.TASK_COMPLETION:
            await self._collect_task_metric(message)
        return None

    async def execute_task(self, task: Task) -> Task:
        task.status = "processing"
        await asyncio.sleep(random.uniform(1, 4))
        task.status = "completed"
        task.updated_at = task.created_at.__class__.now()
        return task

    async def _handle_collect_metric(self, message: Message) -> Message:
        metric_data = message.content.get("metric", {})
        metric_type = metric_data.get("type", "unknown")
        if metric_type not in self.metrics:
            self.metrics[metric_type] = []
        self.metrics[metric_type].append(metric_data)
        return CommunicationProtocol.send_response(
            self, message, {"status": "metric_collected"}
        )

    async def _handle_generate_report(self, message: Message) -> Message:
        report_type = message.content.get("report_type", "summary")
        report = await self._generate_report_data(report_type)
        return CommunicationProtocol.send_response(self, message, {"report": report})

    async def _handle_get_insights(self, message: Message) -> Message:
        insights = await self._analyze_metrics()
        return CommunicationProtocol.send_response(self, message, {"insights": insights})

    async def _collect_task_metric(self, message: Message):
        task_data = message.content.get("result", {})
        metric = {
            "type": "task_completion",
            "task_id": message.task_id,
            "timestamp": message.timestamp.isoformat(),
            **task_data
        }
        if "task_completion" not in self.metrics:
            self.metrics["task_completion"] = []
        self.metrics["task_completion"].append(metric)

    async def _generate_report_data(self, report_type: str) -> Dict[str, Any]:
        await asyncio.sleep(random.uniform(1, 2))
        return {
            "type": report_type,
            "total_tasks": len(self.metrics.get("task_completion", [])),
            "completion_rate": 85,
            "avg_response_time": 2.5,
            "summary": "系统运行正常，任务完成率保持在较高水平"
        }

    async def _analyze_metrics(self) -> List[Dict[str, Any]]:
        await asyncio.sleep(random.uniform(1, 3))
        return [
            {"insight": "任务完成率高于行业平均水平", "confidence": 0.9},
            {"insight": "建议优化高优先级任务的处理流程", "confidence": 0.7},
            {"insight": "客户满意度保持稳定", "confidence": 0.85}
        ]


class SchedulerAgent(Agent):
    def __init__(self, agent_id: str, name: str = "Scheduler Agent"):
        super().__init__(agent_id, AgentType.SCHEDULER, name)
        self.scheduled_tasks: Dict[str, Dict[str, Any]] = {}
        self.execution_queue: asyncio.Queue = asyncio.Queue()

    async def process_message(self, message: Message) -> Optional[Message]:
        if message.message_type == Message.MessageType.REQUEST:
            action = message.content.get("action")
            if action == "schedule_task":
                return await self._handle_schedule_task(message)
            elif action == "cancel_task":
                return await self._handle_cancel_task(message)
            elif action == "get_scheduled_tasks":
                return await self._handle_get_scheduled_tasks(message)
        return None

    async def execute_task(self, task: Task) -> Task:
        task.status = "processing"
        await asyncio.sleep(random.uniform(0.5, 2))
        task.status = "completed"
        task.updated_at = task.created_at.__class__.now()
        return task

    async def _handle_schedule_task(self, message: Message) -> Message:
        task_data = message.content.get("task", {})
        schedule_id = f"SCHED-{len(self.scheduled_tasks) + 1:04d}"
        self.scheduled_tasks[schedule_id] = {
            "id": schedule_id,
            "task_name": task_data.get("name", "Unnamed Scheduled Task"),
            "schedule_time": task_data.get("schedule_time"),
            "status": "scheduled",
            "target_agent": task_data.get("target_agent")
        }
        await self.broadcast({
            "action": "task_scheduled",
            "schedule": self.scheduled_tasks[schedule_id]
        })
        return CommunicationProtocol.send_response(
            self, message, {"schedule_id": schedule_id, "status": "scheduled"}
        )

    async def _handle_cancel_task(self, message: Message) -> Message:
        schedule_id = message.content.get("schedule_id")
        if schedule_id in self.scheduled_tasks:
            self.scheduled_tasks[schedule_id]["status"] = "cancelled"
            return CommunicationProtocol.send_response(
                self, message, {"schedule_id": schedule_id, "status": "cancelled"}
            )
        return CommunicationProtocol.send_response(
            self, message, {"error": "Scheduled task not found"}
        )

    async def _handle_get_scheduled_tasks(self, message: Message) -> Message:
        tasks = list(self.scheduled_tasks.values())
        return CommunicationProtocol.send_response(self, message, {"tasks": tasks})


class MarketingAgent(Agent):
    def __init__(self, agent_id: str, name: str = "Marketing Agent"):
        super().__init__(agent_id, AgentType.MARKETING, name)
        self.campaigns: Dict[str, Dict[str, Any]] = {}

    async def process_message(self, message: Message) -> Optional[Message]:
        if message.message_type == Message.MessageType.REQUEST:
            action = message.content.get("action")
            if action == "create_campaign":
                return await self._handle_create_campaign(message)
            elif action == "update_campaign":
                return await self._handle_update_campaign(message)
            elif action == "launch_campaign":
                return await self._handle_launch_campaign(message)
        return None

    async def execute_task(self, task: Task) -> Task:
        task.status = "processing"
        await asyncio.sleep(random.uniform(2, 4))
        task.status = "completed"
        task.updated_at = task.created_at.__class__.now()
        return task

    async def _handle_create_campaign(self, message: Message) -> Message:
        campaign_data = message.content.get("campaign", {})
        campaign_id = f"CMP-{len(self.campaigns) + 1:04d}"
        self.campaigns[campaign_id] = {
            "id": campaign_id,
            "name": campaign_data.get("name", "Unnamed Campaign"),
            "type": campaign_data.get("type", "general"),
            "status": "draft",
            "target_audience": campaign_data.get("target_audience", []),
            "budget": campaign_data.get("budget", 0)
        }
        return CommunicationProtocol.send_response(
            self, message, {"campaign_id": campaign_id, "status": "created"}
        )

    async def _handle_update_campaign(self, message: Message) -> Message:
        campaign_id = message.content.get("campaign_id")
        updates = message.content.get("updates", {})
        if campaign_id in self.campaigns:
            self.campaigns[campaign_id].update(updates)
            return CommunicationProtocol.send_response(
                self, message, {"campaign_id": campaign_id, "status": "updated"}
            )
        return CommunicationProtocol.send_response(
            self, message, {"error": "Campaign not found"}
        )

    async def _handle_launch_campaign(self, message: Message) -> Message:
        campaign_id = message.content.get("campaign_id")
        if campaign_id in self.campaigns:
            self.campaigns[campaign_id]["status"] = "active"
            await self.broadcast({
                "action": "campaign_launched",
                "campaign": self.campaigns[campaign_id]
            })
            return CommunicationProtocol.send_response(
                self, message, {"campaign_id": campaign_id, "status": "launched"}
            )
        return CommunicationProtocol.send_response(
            self, message, {"error": "Campaign not found"}
        )