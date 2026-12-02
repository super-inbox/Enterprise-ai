# Recursive Task Executor
import pandas as pd

from core import actions
from core.config import settings
from core.log import logger
from integration import gcs, openapi, utils


def fn_process_task(project_desc_table, task_description, bucket_name='curify'):
    
    project_context = project_desc_table.to_string(index=False)
    task_analysis = fn_analyze_task(project_context, task_description)

    if task_analysis:
        execution_status = []
        execution_results = task_analysis.copy()
        execution_results['deliverables'] = ''

        def traverse(node, previous_output=None):
            if not node:  # If the node is None or invalid
                return  # Exit if the node is invalid

            # Check if there is a condition to evaluate
            if "check" in node:
                # Safely attempt to retrieve the value from execution_results
                if node["check"] in execution_results:
                    value = execution_results[node["check"]]  # Evaluate the check condition
                    traverse(node.get(value, node.get("default")), previous_output)
                else:
                    # Log an error and exit, but keep partial results
                    logger.error(f"Key '{node['check']}' not found in execution_results.")
                    return
        
            # If the node contains an action
            elif "action" in node:
                action_name = node["action"]
                input_key = node.get("input", 'task_topic')

                if input_key in execution_results.keys():
                    inputs = {input_key: execution_results[input_key]}
                else:
                    # Log an error and exit, but keep partial results
                    logger.error(f"Workflow action {action_name} input key {input_key} not in execution_results.")
                    return

                logger.debug(f"Executing: {action_name} with inputs: {inputs}")
                
                # Execute the action function
                action_func = settings.ACTION_MAP.get(action_name, actions.unsupported_task)
                try:
                    output = action_func(**inputs)
                except Exception as e:
                    # Handle action function failure
                    logger.error(f"Error executing action '{action_name}': {e}")
                    return

                # Store execution results or append to previous outputs
                execution_status.append({"action": action_name, "output": output})

                # Check if 'output' field exists in the node
                if 'output' in node:
                    # If 'output' exists, assign the output to execution_results with the key from node['output']
                    execution_results[node['output']] = output
                else:
                    # If 'output' does not exist, append the output to 'deliverables'
                    execution_results['deliverables'] += output
                
                # Traverse to the next node, if it exists
                if "next" in node and node["next"]:
                    traverse(node["next"], previous_output)

        try:
            traverse(settings.TASK_WORKFLOW_TREE["start"])
            execution_results['doc_url'] = gcs.generate_document(task_description, execution_results)
        except Exception as e:
            logger.error(f"Traverse Error: {e}")
        finally:
            # Always return partial results, even if an error occurs
            return task_analysis, pd.DataFrame(execution_status), execution_results
    else:
        logger.error("Empty task analysis.")
        return {}, pd.DataFrame(), {}
    
def fn_analyze_task(project_context, task_description):
    prompt = (
            f"You are working in the context of {project_context}. "
            f"Your task is to analyze the task: {task_description} "
            "Please analyze the following aspects: "
            "1) Determine which project this item belongs to. If the idea does not belong to any existing project, categorize it under 'Other'. "
            "2) Assess whether this idea can be treated as a concrete task. "
            "3) Evaluate whether a document can be generated as an intermediate result. "
            "4) Identify the appropriate category of the task. Possible categories are: 'Blogs/Papers', 'Tools', 'Brainstorming', 'Issues', and 'Others'. "
            "5) Extract the topic of the task. "
            "Please provide the output in JSON format using the structure below: "
            "{"
            "  \"description\": \"\", "
            "  \"project_association\": \"\", "
            "  \"is_task\": \"Yes/No\", "
            "  \"is_document\": \"Yes/No\", "
            "  \"task_category\": \"\", "
            "  \"task_topic\": \"\" "
            "}"
        )
    res_task_analysis = openapi.call_openai_api(prompt)

    try:
        json_task_analysis = utils.validate_and_extract_json(res_task_analysis)

        return json_task_analysis
    except ValueError as e:
        logger.debug("ValueError occurred: %s", str(e), exc_info=True)  # Log the exception details
        return None