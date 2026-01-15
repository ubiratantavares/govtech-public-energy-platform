import logging
import json
from datetime import datetime

class AcontextClient:
    """
    Mock do cliente Acontext para registro de contexto e memória de agentes.
    Em produção, isso se conectaria à plataforma Acontext via API.
    """
    def __init__(self):
        self.logger = logging.getLogger("Acontext")
        self.session_id = f"session_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.memory = []

    def log_thought(self, agent_name: str, thought: str):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "THOUGHT",
            "agent": agent_name,
            "content": thought
        }
        self.memory.append(entry)
        self.logger.info(f"[{agent_name}] THOUGHT: {thought}")

    def log_action(self, agent_name: str, tool: str, tool_input: str):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "ACTION",
            "agent": agent_name,
            "tool": tool,
            "input": tool_input
        }
        self.memory.append(entry)
        self.logger.info(f"[{agent_name}] ACTION: {tool}({tool_input})")

    def log_observation(self, agent_name: str, observation: str):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "OBSERVATION",
            "agent": agent_name,
            "content": observation
        }
        self.memory.append(entry)
        self.logger.info(f"[{agent_name}] OBSERVATION: {observation[:100]}...")

    def get_context(self):
        return self.memory
