from core.config import settings
from core.log import logger
from todoist_api_python.api import TodoistAPI

todoist_api = TodoistAPI(settings.TODOIST_API_KEY)

# Fetch recent Todoist task
def fetch_todoist_task():
    try:
        tasks = todoist_api.get_tasks()
        if tasks:
            recent_task = tasks[0]  # Fetch the most recent task
            return f"Recent Task: {recent_task.content}"
        return "No tasks found in Todoist."
    except Exception as e:
        return f"Error fetching tasks: {str(e)}"

def add_to_todoist(task_topic, todoist_priority = 3):
    try:
        # Create a task in Todoist using the Todoist API
        # Assuming you have a function `todoist_api.add_task()` that handles the API request
        todoist_api.add_task(
            content=task_topic,
            priority=todoist_priority
        )
        msg = f"Task added: {task_topic} with priority {todoist_priority}"
        logger.debug(msg)

        return msg
    except Exception as e:
        # Return an error message if something goes wrong
        return f"An error occurred: {e}"  

# def save_todo(reasoning_steps):
#     """
#     Save reasoning steps to Todoist as tasks.

#     Args:
#         reasoning_steps (list of dict): A list of steps with "step" and "priority" keys.
#     """
#     try:
#         # Validate that reasoning_steps is a list
#         if not isinstance(reasoning_steps, list):
#             raise ValueError("The input reasoning_steps must be a list.")

#         # Iterate over the reasoning steps
#         for step in reasoning_steps:
#             # Ensure each step is a dictionary and contains required keys
#             if not isinstance(step, dict) or "step" not in step or "priority" not in step:
#                 logger.error(f"Invalid step data: {step}, skipping.")
#                 continue

#             task_content = step["step"]
#             priority_level = step["priority"]

#             # Map priority to Todoist's priority levels (1 - low, 4 - high)
#             priority_mapping = {"Low": 1, "Medium": 2, "High": 4}
#             todoist_priority = priority_mapping.get(priority_level, 1)  # Default to low if not found

#             # Create a task in Todoist using the Todoist API
#             # Assuming you have a function `todoist_api.add_task()` that handles the API request
#             todoist_api.add_task(
#                 content=task_content,
#                 priority=todoist_priority
#             )

#             logger.debug(f"Task added: {task_content} with priority {priority_level}")

#         return "All tasks processed."
#     except Exception as e:
#         # Return an error message if something goes wrong
#         return f"An error occurred: {e}"