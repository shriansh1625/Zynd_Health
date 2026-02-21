from zyndai_agent.identity import IdentityManager
import zyndai_agent.agent

print("=== IDENTITY MANAGER METHODS ===")
# This will show us how to create or load a DID
for item in dir(IdentityManager):
    if not item.startswith("__"):
        print(f" 🔑 {item}")

print("\n=== AGENT MODULE CONTENTS ===")
# This will show us how to spin up our Ambulance and Hospital agents
for item in dir(zyndai_agent.agent):
    if not item.startswith("__"):
        print(f" 🤖 {item}")