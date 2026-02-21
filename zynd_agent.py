from zyndai_agent.agent import AgentConfig, ZyndAIAgent
from zyndai_agent.message import AgentMessage
from dotenv import load_dotenv
import os

load_dotenv()

# Configure your agent
config = AgentConfig(
    name="Zynd Alpha Trauma Agent",
    description="Processes emergency telemetry and generates MIST report",
    capabilities={
        "services": ["trauma_analysis", "emergency_processing"],
        "ai": ["nlp", "vision"],
        "protocols": ["http"]
    },
    webhook_host="0.0.0.0",
    webhook_port=5005,
    registry_url="https://registry.zynd.ai",
    api_key=os.environ["ZYND_API_KEY"]
)

agent = ZyndAIAgent(agent_config=config)

print("Agent ID:", agent.agent_id)
print("Webhook:", agent.webhook_url)


# 🔥 Connect your existing system here
def handler(message: AgentMessage, topic: str):
    data = message.content
    print("Received from Zynd:", data)

    # ---- CALL YOUR EXISTING LOGIC ----
    # Example:
    # result = your_langchain_function(data)

    result = {
        "status": "processed",
        "mist": "Generated MIST report",
        "priority": "Level-1"
    }

    agent.set_response(message.message_id, result)


agent.add_message_handler(handler)

print("Zynd Agent running...")

while True:
    pass