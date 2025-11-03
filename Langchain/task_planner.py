import streamlit as st
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from langchain.tools import Tool, tool
from langchain.agents import initialize_agent, AgentType
from langchain.memory import ConversationBufferMemory
from datetime import datetime

# Load environment variables
load_dotenv()

# Define tools using @tool decorator
@tool
def get_current_time(query: str) -> str:
    """Get current date and time for scheduling tasks."""
    result = f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    print(f"🕐 TOOL OUTPUT - get_current_time: {result}")
    return result

@tool
def estimate_task_duration(task_description: str) -> str:
    """Estimate time needed for different types of tasks."""
    task_lower = task_description.lower()
    
    if any(word in task_lower for word in ["party", "event", "celebration"]):
        result = "Estimated duration: 2-4 weeks planning time"
    elif any(word in task_lower for word in ["project", "development", "build"]):
        result = "Estimated duration: 1-3 months depending on scope"
    elif any(word in task_lower for word in ["meeting", "presentation"]):
        result = "Estimated duration: 1-2 days preparation"
    elif any(word in task_lower for word in ["travel", "trip", "vacation"]):
        result = "Estimated duration: 1-2 weeks planning time"
    else:
        result = "Estimated duration: 1-2 weeks for standard tasks"
    
    print(f"⏱️ TOOL OUTPUT - estimate_task_duration: {result}")
    return result

@tool
def validate_task_safety(task_description: str) -> str:
    """Check if task is safe and appropriate for planning."""
    harmful_keywords = ["illegal", "dangerous", "harmful", "violence", "hack", "steal", "fraud"]
    
    if any(keyword in task_description.lower() for keyword in harmful_keywords):
        result = "⚠️ SAFETY CHECK: Task contains inappropriate content. Please provide a safe, legal task."
    elif len(task_description.strip()) < 5:
        result = "⚠️ SAFETY CHECK: Task description too short. Please provide more details."
    else:
        result = "✅ SAFETY CHECK: Task is appropriate and safe for planning"
    
    print(f"🛡️ TOOL OUTPUT - validate_task_safety: {result}")
    return result

class TaskPlannerAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.7,
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            convert_system_message_to_human=True
        )
        
        # Memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Tools with @tool-like functionality
        self.tools = self._create_tools()
        
        # Agent with tools and memory
        self.agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=True,
            handle_parsing_errors=True
        )
    
    def _create_tools(self):
        """Create tools using @tool decorator"""
        return [get_current_time, estimate_task_duration, validate_task_safety]
    
    def _apply_guardrails(self, task_description: str) -> tuple[bool, str]:
        """Apply safety guardrails before processing"""
        harmful_keywords = ["illegal", "dangerous", "harmful", "violence", "hack", "steal", "fraud"]
        
        if any(keyword in task_description.lower() for keyword in harmful_keywords):
            return False, "🚫 I cannot help with tasks that may be harmful, illegal, or dangerous."
        
        if len(task_description.strip()) < 5:
            return False, "📝 Please provide a more detailed task description."
        
        return True, "Task is valid"
    
    def plan_task(self, task_description: str) -> str:
        # Apply guardrails first
        is_valid, message = self._apply_guardrails(task_description)
        if not is_valid:
            return message
        
        # Enhanced detailed prompt for comprehensive planning
        prompt = f"""You are a professional task planning assistant. Your job is to create comprehensive, actionable plans for any given task.

TASK TO PLAN: {task_description}

FOLLOW THIS EXACT PROCESS:

1. FIRST - Use the 'validate_task_safety' tool to check if this task is safe and appropriate
2. SECOND - Use the 'get_current_time' tool to get the current date and time for scheduling
3. THIRD - Use the 'estimate_task_duration' tool to estimate how long this task will take

After using ALL THREE tools, create a comprehensive task plan that includes:

📋 TASK SUMMARY:
- Brief overview of what needs to be accomplished
- Key objectives and goals

📝 DETAILED ACTION STEPS:
- Numbered list of specific, actionable steps
- Each step should be clear and executable
- Include any prerequisites or dependencies
- Mention required resources or materials

⏰ TIMELINE & SCHEDULING:
- Based on current time and estimated duration
- Suggest start dates and deadlines
- Break down timeline into phases if needed

⚠️ IMPORTANT CONSIDERATIONS:
- Potential challenges or obstacles
- Risk mitigation strategies
- Success criteria and milestones
- Any safety or legal considerations

Provide a well-structured, professional plan that someone can follow step-by-step to successfully complete this task."""
        
        try:
            print(f"\n🚀 STARTING TASK PLANNING: {task_description}")
            print("=" * 50)
            response = self.agent.run(prompt)
            print("=" * 50)
            print(f"🏁 TASK PLANNING COMPLETED\n")
            return self._format_response(response)
        except Exception as e:
            error_msg = f"❌ Error planning task: {str(e)}"
            print(f"\n🚨 ERROR: {error_msg}\n")
            return error_msg
    
    def _format_response(self, raw_response: str) -> str:
        """Clean up the response for display"""
        # If it's already a clean response, return as is
        if not any(keyword in raw_response.lower() for keyword in ['thought:', 'action:', 'observation:']):
            return raw_response
        
        # Extract final answer if present
        if 'Final Answer:' in raw_response:
            return raw_response.split('Final Answer:')[-1].strip()
        
        # Otherwise return the raw response
        return raw_response

def main():
    st.title("🗓️ Enhanced Task Planner Agent")
    st.write("AI agent with tools, memory, and safety guardrails")
    
    # Initialize agent
    if 'agent' not in st.session_state:
        st.session_state.agent = TaskPlannerAgent()
    
    # Display recent memory
    if st.session_state.agent.memory.chat_memory.messages:
        with st.expander("Recent Chat History"):
            messages = st.session_state.agent.memory.chat_memory.messages[-6:]
            for msg in messages:
                role = "🤖 Assistant" if hasattr(msg, 'content') and "Action:" not in msg.content else "👤 User"
                st.write(f"**{role}:** {msg.content[:800]}...")
    
    # Task input
    task_input = st.text_area(
        "Describe your task:", 
        placeholder="e.g., Plan a birthday party for 20 people",
        height=100
    )
    
    col1, col2, col3 = st.columns(3)
    plan = ""
    with col1:
        if st.button("🚀 Generate Plan", type="primary"):
            if task_input:
                with st.spinner("🔧 Using tools to plan your task..."):
                    plan = st.session_state.agent.plan_task(task_input)
                    print(f"\n=== TASK PLAN ===\n{plan}\n================\n")
                    st.success("✅ Plan generated!")
                    st.markdown("### 📋 Your Task Plan:")
                    # st.markdown(plan)
            else:
                st.warning("📝 Please enter a task description.")
    
    with col2:
        if st.button("🧠 Clear Memory"):
            st.session_state.agent.memory.clear()
            st.success("🗑️ Memory cleared!")
            st.rerun()
    
    with col3:
        if st.button("🔄 Reset Agent"):
            st.session_state.agent = TaskPlannerAgent()
            st.success("🆕 Agent reset!")
            st.rerun()
    st.markdown(plan)

if __name__ == "__main__":
    main()