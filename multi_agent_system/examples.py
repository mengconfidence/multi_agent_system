import asyncio
import logging
from .main import MultiAgentSystem
from .base import AgentType
from .communication import CommunicationProtocol


async def example_customer_support_workflow():
    logging.info("=== 示例1: 客户支持工单处理流程 ===")
    
    system = MultiAgentSystem()
    await system.initialize()

    cs_agent = await system.get_agent_by_type(AgentType.CUSTOMER_SERVICE)
    analytics_agent = await system.get_agent_by_type(AgentType.ANALYTICS)
    operations_agent = await system.get_agent_by_type(AgentType.OPERATIONS)

    if cs_agent:
        response = await CommunicationProtocol.send_request(
            cs_agent,
            cs_agent.agent_id,
            {
                "action": "create_ticket",
                "ticket": {
                    "customer_name": "张三",
                    "issue": "订单延迟发货",
                    "priority": "high"
                }
            }
        )
        logging.info(f"工单创建响应: {response}")

    await asyncio.sleep(2)

    if analytics_agent:
        response = await CommunicationProtocol.send_request(
            analytics_agent,
            analytics_agent.agent_id,
            {"action": "generate_report", "report_type": "support_summary"}
        )
        logging.info(f"分析报告响应: {response}")

    if operations_agent:
        response = await CommunicationProtocol.send_request(
            operations_agent,
            operations_agent.agent_id,
            {
                "action": "create_task",
                "task": {
                    "name": "处理订单延迟问题",
                    "description": "调查并解决张三的订单延迟发货问题",
                    "priority": "high"
                }
            }
        )
        logging.info(f"任务创建响应: {response}")

    await asyncio.sleep(3)
    await system.shutdown()


async def example_marketing_campaign():
    logging.info("\n=== 示例2: 营销活动管理流程 ===")
    
    system = MultiAgentSystem()
    await system.initialize()

    marketing_agent = await system.get_agent_by_type(AgentType.MARKETING)
    scheduler_agent = await system.get_agent_by_type(AgentType.SCHEDULER)
    analytics_agent = await system.get_agent_by_type(AgentType.ANALYTICS)

    if marketing_agent:
        create_response = await CommunicationProtocol.send_request(
            marketing_agent,
            marketing_agent.agent_id,
            {
                "action": "create_campaign",
                "campaign": {
                    "name": "双十一促销活动",
                    "type": "sales_promotion",
                    "target_audience": ["新用户", "VIP会员"],
                    "budget": 500000
                }
            }
        )
        logging.info(f"营销活动创建响应: {create_response}")

        campaign_id = create_response.content.get("campaign_id")
        if campaign_id:
            launch_response = await CommunicationProtocol.send_request(
                marketing_agent,
                marketing_agent.agent_id,
                {"action": "launch_campaign", "campaign_id": campaign_id}
            )
            logging.info(f"营销活动启动响应: {launch_response}")

    if scheduler_agent:
        schedule_response = await CommunicationProtocol.send_request(
            scheduler_agent,
            scheduler_agent.agent_id,
            {
                "action": "schedule_task",
                "task": {
                    "name": "活动数据收集",
                    "schedule_time": (asyncio.get_event_loop().time() + 5).__str__(),
                    "target_agent": analytics_agent.agent_id if analytics_agent else ""
                }
            }
        )
        logging.info(f"任务调度响应: {schedule_response}")

    await asyncio.sleep(5)

    if analytics_agent:
        insights_response = await CommunicationProtocol.send_request(
            analytics_agent,
            analytics_agent.agent_id,
            {"action": "get_insights"}
        )
        logging.info(f"洞察分析响应: {insights_response}")

    await asyncio.sleep(2)
    await system.shutdown()


async def example_workflow_execution():
    logging.info("\n=== 示例3: 工作流执行演示 ===")
    
    system = MultiAgentSystem()
    await system.initialize()

    workflow_data = {
        "name": "客户问题处理流程",
        "description": "从工单创建到问题解决的完整流程",
        "nodes": [
            {
                "type": "start",
                "name": "开始",
                "next_nodes": ["node2"]
            },
            {
                "type": "task",
                "name": "创建工单",
                "agent_type": "customer_service",
                "action": "create_ticket",
                "parameters": {"priority": "high"},
                "next_nodes": ["node3"]
            },
            {
                "type": "task",
                "name": "分析问题",
                "agent_type": "analytics",
                "action": "get_insights",
                "next_nodes": ["node4"]
            },
            {
                "type": "task",
                "name": "创建处理任务",
                "agent_type": "operations",
                "action": "create_task",
                "next_nodes": ["node5"]
            },
            {
                "type": "end",
                "name": "结束"
            }
        ]
    }

    workflow_id = await system.create_workflow(workflow_data)
    logging.info(f"工作流创建成功: {workflow_id}")

    instance_id = await system.start_workflow(workflow_id, {"customer_name": "李四", "issue": "产品质量问题"})
    logging.info(f"工作流实例启动: {instance_id}")

    await asyncio.sleep(10)

    status = await system.workflow_engine.get_workflow_status(instance_id)
    logging.info(f"工作流状态: {status}")

    await system.shutdown()


async def example_multi_agent_broadcast():
    logging.info("\n=== 示例4: 多Agent广播通信 ===")
    
    system = MultiAgentSystem()
    await system.initialize()

    operations_agent = await system.get_agent_by_type(AgentType.OPERATIONS)

    if operations_agent:
        await operations_agent.broadcast({
            "action": "system_announcement",
            "message": "系统将于今晚22:00进行例行维护，请提前做好准备",
            "maintenance_time": "2024-01-15 22:00"
        })
        logging.info("系统公告已广播")

    await asyncio.sleep(3)

    agent_status = system.get_agent_status()
    logging.info("当前Agent状态:")
    for status in agent_status:
        logging.info(f"  - {status['name']}: 运行中={status['is_running']}, 队列大小={status['queue_size']}")

    await system.shutdown()


async def run_all_examples():
    logging.basicConfig(level=logging.INFO)
    
    await example_customer_support_workflow()
    await example_marketing_campaign()
    await example_workflow_execution()
    await example_multi_agent_broadcast()


if __name__ == "__main__":
    asyncio.run(run_all_examples())