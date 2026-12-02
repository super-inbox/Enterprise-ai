# evernote_client = EvernoteClient(token=EVERNOTE_API_TOKEN, sandbox=False)
# note_store = evernote_client.get_note_store()

# def add_to_evernote(task_topic, notebook_title="Inspirations"):
#     """
#     Add a task topic to the 'Inspirations' notebook in Evernote. If the notebook doesn't exist, create it.

#     Args:
#         task_topic (str): The content of the task to be added.
#         notebook_title (str): The title of the Evernote notebook. Default is 'Inspirations'.
#     """
#     try:
#         # Check if the notebook exists
#         notebooks = note_store.listNotebooks()
#         notebook = next((nb for nb in notebooks if nb.name == notebook_title), None)

#         # If the notebook doesn't exist, create it
#         if not notebook:
#             notebook = Types.Notebook()
#             notebook.name = notebook_title
#             notebook = note_store.createNotebook(notebook)

#         # Search for an existing note with the same title
#         filter = NoteStore.NoteFilter()
#         filter.notebookGuid = notebook.guid
#         filter.words = notebook_title
#         notes_metadata_result = note_store.findNotesMetadata(filter, 0, 1, NoteStore.NotesMetadataResultSpec(includeTitle=True))

#         # If a note with the title exists, append to it; otherwise, create a new note
#         if notes_metadata_result.notes:
#             note_guid = notes_metadata_result.notes[0].guid
#             existing_note = note_store.getNote(note_guid, True, False, False, False)
#             existing_note.content = existing_note.content.replace("</en-note>", f"<div>{task_topic}</div></en-note>")
#             note_store.updateNote(existing_note)
#         else:
#             # Create a new note
#             note = Types.Note()
#             note.title = notebook_title
#             note.notebookGuid = notebook.guid
#             note.content = f'<?xml version="1.0" encoding="UTF-8"?>' \
#                            f'<!DOCTYPE en-note SYSTEM "http://xml.evernote.com/pub/enml2.dtd">' \
#                            f'<en-note><div>{task_topic}</div></en-note>'
#             note_store.createNote(note)

#         print(f"Task '{task_topic}' successfully added to Evernote under '{notebook_title}'.")
#     except Exception as e:
#         print(f"Error adding task to Evernote: {e}")