
"""
Example script for running the weather assistant graph.

Run with `poetry run python -m scripts/example_script.py`
"""
# Import the graph from the installed package
import asyncio
from template_project import example_graph
from template_project.example_graph.configuration import WeatherAssistantGraphAgentConfiguration
from template_project.example_graph.state import WeatherStateInput
from dotenv import load_dotenv


async def main():
    """Main async function to run the graph."""
    load_dotenv()

    print(f"Graph loaded: {example_graph.name}")
    print("=" * 80)

    async for chunk in example_graph.astream(
        input=WeatherStateInput(user_message="What's the weather at my location today?"),
        context=WeatherAssistantGraphAgentConfiguration(),
        stream_mode="updates",
    ):
        # Handle agent chunks
        if "agent" in chunk:
            last_message = chunk["agent"]["messages"][-1]

            # Check if agent is calling tools
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                for tool_call in last_message.tool_calls:
                    print(f"\n🔧 Calling tool: {tool_call['name']}")
                    if tool_call.get('args'):
                        print(f"   Arguments: {tool_call['args']}")

            # Check if agent has a final response
            elif last_message.content:
                print(f"\n💬 Agent Response:\n{last_message.content}")

        # Handle tool output chunks
        if "tools" in chunk:
            tool_message = chunk["tools"]["messages"][-1]
            print(f"\n✅ Tool '{tool_message.name}' returned:")
            print(f"   {tool_message.content}")


if __name__ == "__main__":
    asyncio.run(main())
