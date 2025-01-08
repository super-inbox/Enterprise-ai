# Set the GOOGLE_APPLICATION_CREDENTIALS environment variable
# Define all actions as functions
# Mock Functions for Task Actions
def add_to_evernote(task_topic):
    return f"Task added to Evernote with title '{task_topic}'."

def add_to_todoist(task_topic):
    pass

def find_reference(task_topic):
    """Finds a reference related to the task topic."""
    print(f"Finding reference for topic: {task_topic}")
    return f"Reference found for topic: {task_topic}"

def generate_summary(reference):
    """Generates a summary of the reference."""
    print(f"Generating summary for reference: {reference}")
    return f"Summary of {reference}"

def suggest_relevance(summary):
    """Suggests how the summary relates to the project."""
    print(f"Suggesting relevance of summary: {summary}")
    return f"Relevance of {summary} suggested"

def tool_research(task_topic):
    """Performs tool research and returns analysis."""
    print("Performing tool research")
    return "Tool analysis data"

def generate_comparison_table(tool_analysis):
    """Generates a comparison table for a competitive tool."""
    print(f"Generating comparison table for analysis: {tool_analysis}")
    return f"Comparison table for {tool_analysis}"

def generate_integration_memo(tool_analysis):
    """Generates an integration memo for a tool."""
    print(f"Generating integration memo for analysis: {tool_analysis}")
    return f"Integration memo for {tool_analysis}"

def analyze_issue(task_topic):
    """Analyzes an issue and returns the analysis."""
    print("Analyzing issue")
    return "Issue analysis data"

def generate_issue_memo(issue_analysis):
    """Generates an issue memo based on the analysis."""
    print(f"Generating issue memo for analysis: {issue_analysis}")
    return f"Issue memo for {issue_analysis}"

def list_ideas(task_topic):
    """Lists potential ideas for brainstorming."""
    print("Listing ideas")
    return ["Idea 1", "Idea 2", "Idea 3"]

def construct_matrix(ideas):
    """Constructs a matrix (e.g., feasibility or impact/effort) for the ideas."""
    print(f"Constructing matrix for ideas: {ideas}")
    return {"Idea 1": "High Impact/Low Effort", "Idea 2": "Low Impact/High Effort", "Idea 3": "High Impact/High Effort"}

def prioritize_ideas(matrix):
    """Prioritizes ideas based on the matrix."""
    print(f"Prioritizing ideas based on matrix: {matrix}")
    return ["Idea 3", "Idea 1", "Idea 2"]

def setup_action_plan(prioritized_ideas):
    """Sets up an action plan based on the prioritized ideas."""
    print(f"Setting up action plan for ideas: {prioritized_ideas}")
    return f"Action plan created for {prioritized_ideas}"

def unsupported_task(task_topic):
    """Handles unsupported tasks."""
    print("Task not supported")
    return "Unsupported task"

def get_global_vars():
    return globals()