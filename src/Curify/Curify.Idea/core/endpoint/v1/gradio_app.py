import logging
import os
import pandas as pd
import gradio as gr
from core import processor
from integration import utils

# Shared state variables
shared_state = {"project_desc_table": pd.DataFrame(), "task_analysis_txt": "", "execution_status": pd.DataFrame(), "execution_results": {}}

def update_gradio_state(project_desc_table, task_analysis_txt, execution_status, execution_results):
    # You can update specific components like Textbox or State
    shared_state['project_desc_table'] = project_desc_table
    shared_state['task_analysis_txt'] = task_analysis_txt
    shared_state['execution_status'] = execution_status
    shared_state['execution_results'] = execution_results
    return True

# # Initialize the database
# new_db = 'curify.db'

# # Copy the old database to a new one
# shutil.copy("curify_idea.db", new_db)

#create_db(new_db)
#enable_wal_mode(new_db)
def project_extraction(project_description):

    str_projects = utils.extract_ideas('AI-powered tools for productivity', project_description)
    json_projects = utils.convert_to_listed_json(str_projects)

    project_desc_table = utils.json_to_pandas(json_projects)
    update_gradio_state(project_desc_table, "", pd.DataFrame(), {})
    return project_desc_table

# Mock Gmail Login Function
def mock_login(email):
    if email.endswith("@gmail.com"):
        return f"✅ Logged in as {email}", gr.update(visible=False), gr.update(visible=True)
    else:
        return "❌ Invalid Gmail address. Please try again.", gr.update(), gr.update()

# User Onboarding Function
def onboarding_survey(role, industry, project_description):
    return (project_extraction(project_description),
            gr.update(visible=False), gr.update(visible=True))

# Gradio Demo
def create_gradio_interface(state=None):
    with gr.Blocks(
        css="""
        .gradio-table td {
            white-space: normal !important;
            word-wrap: break-word !important;
        }
        .gradio-table {
            width: 100% !important;  /* Adjust to 100% to fit the container */
            table-layout: fixed !important;  /* Fixed column widths */
            overflow-x: hidden !important;  /* Disable horizontal scrolling */
        }
        .gradio-container {
            overflow-x: hidden !important;  /* Disable horizontal scroll for entire container */
            padding: 0 !important;  /* Remove any default padding */
        }
        .gradio-column {
            max-width: 100% !important;  /* Ensure columns take up full width */
            overflow: hidden !important;  /* Hide overflow to prevent horizontal scroll */
        }
        .gradio-row {
            overflow-x: hidden !important;  /* Prevent horizontal scroll on rows */
        }
    """) as demo:

    # Page 1: Mock Gmail Login
        with gr.Group(visible=True) as login_page:
            gr.Markdown("### **1️⃣ Login with Gmail**")
            email_input = gr.Textbox(label="Enter your Gmail Address", placeholder="example@gmail.com")
            login_button = gr.Button("Login")
            login_result = gr.Textbox(label="Login Status", interactive=False, visible=False)
        # Page 2: User Onboarding
        with gr.Group(visible=False) as onboarding_page:
            gr.Markdown("### **2️⃣ Tell Us About Yourself**")
            role = gr.Textbox(label="What is your role?", placeholder="e.g. Developer, Designer")
            industry = gr.Textbox(label="Which industry are you in?", placeholder="e.g. Software, Finance")
            project_description = gr.Textbox(label="Describe your project", placeholder="e.g. A task management app")
            submit_survey = gr.Button("Submit")

        # Page 3: Mock Integrations with Separate Buttons
        with gr.Group(visible=False) as integrations_page:
            gr.Markdown("### **3️⃣ Connect Integrations**")
            gr.Markdown("Click on the buttons below to connect each tool:")

            # Separate Buttons and Results for Each Integration
            todoist_button = gr.Button("Connect to Todoist")
            todoist_result = gr.Textbox(label="Todoist Status", interactive=False, visible=False)
            
            evernote_button = gr.Button("Connect to Evernote")
            evernote_result = gr.Textbox(label="Evernote Status", interactive=False, visible=False)
            
            calendar_button = gr.Button("Connect to Google Calendar")
            calendar_result = gr.Textbox(label="Google Calendar Status", interactive=False, visible=False)

            # Skip Button to proceed directly to next page
            skip_integrations = gr.Button("Skip ➡️")
            next_button = gr.Button("Proceed to QR Code")

        with gr.Group(visible=False) as qr_code_page:
            # Page 4: QR Code and Curify Ideas
            gr.Markdown("## Curify: Unified AI Tools for Productivity")
            
            with gr.Tab("Curify Idea"):
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("#### ** QR Code**")
                        # Path to your local SVG file
                        svg_file_path = "./static/qr.svg"
                        # Load the SVG content
                        svg_content = utils.load_svg_with_size(svg_file_path, width="200px", height="200px")
                        gr.HTML(svg_content)

                    # Column 1: Webpage rendering
                    with gr.Column():
                        
                        gr.Markdown("## Projects Overview")
                        project_desc_table = gr.DataFrame(
                            type="pandas"
                        )

                        gr.Markdown("## Enter task message.")
                        idea_input = gr.Textbox(
                            label=None,
                            placeholder="Describe the task you want to execute (e.g., Research Paper Review)")
            
                        task_btn = gr.Button("Generate Task Steps")
                        fetch_state_btn = gr.Button("Fetch Updated State")

                    with gr.Column():
                        gr.Markdown("## Task analysis")
                        task_analysis_txt = gr.Textbox(
                            label=None,
                            placeholder="Here is the execution status of your task...")

                        gr.Markdown("## Execution status")
                        execution_status = gr.DataFrame(
                            type="pandas"
                        )
                        gr.Markdown("## Execution output")
                        execution_results = gr.JSON(
                            label=None
                        )
                        state_output = gr.State()  # Add a state output to hold the state

                task_btn.click(
                    processor.fn_process_task, 
                    inputs=[project_desc_table, idea_input], 
                    outputs=[task_analysis_txt, execution_status, execution_results]
                )

                fetch_state_btn.click(
                    utils.fetch_updated_state, 
                    inputs=None, 
                    outputs=[project_desc_table, task_analysis_txt, execution_status, execution_results]
                )

                # Page 1 -> Page 2 Transition
                login_button.click(
                    mock_login, 
                    inputs=email_input, 
                    outputs=[login_result, login_page, onboarding_page]
                )

                # Page 2 -> Page 3 Transition (Submit and Skip)
                submit_survey.click(
                    onboarding_survey, 
                    inputs=[role, industry, project_description], 
                    outputs=[project_desc_table, onboarding_page, integrations_page]
                )

                # Integration Buttons
                todoist_button.click(utils.integrate_todoist, outputs=todoist_result)
                evernote_button.click(utils.integrate_evernote, outputs=evernote_result)
                calendar_button.click(utils.integrate_calendar, outputs=calendar_result)

                # Skip Integrations and Proceed
                skip_integrations.click(
                    lambda: (gr.update(visible=False), gr.update(visible=True)),
                    outputs=[integrations_page, qr_code_page]
                )

        # # Set the load_fn to initialize the state when the page is loaded
        # demo.load(
        #     curify_ideas, 
        #     inputs=[project_input, idea_input], 
        #     outputs=[task_steps, task_analysis_txt, state_output]
        # )
    return demo
    # Load function to initialize the state
    # demo.load(load_fn, inputs=None, outputs=[state])  # Initialize the state when the page is loaded


logging.debug(f"Gradio version: {gr.__version__}")
demo = create_gradio_interface()
# Use Gradio's `server_app` to get an ASGI app for Blocks
# gradio_asgi_app = gr.routes.App.create_app(demo)

# Dynamically check for the Gradio asset directory
gradio_assets_path = os.path.join(os.path.dirname(gr.__file__), "static")