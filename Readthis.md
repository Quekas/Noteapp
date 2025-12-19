# NoteApp (Version 2.0)

Description:

Simple way to create, save, search and delete notes, also supports light and dark theme. Was made with the idea to write any text on the fly, while working or doing any other activity that requires a quick remainder (note), and keep going. The aim is to be as simple and quick as possible. Made in Kivy 2.3.1 and Kivymd 2.0.1dev0.

Installation

To run this version, you need Python installed along with the Kivy and KivyMD libraries:

pip install kivy==2.3.1
pip install <https://github.com/kivymd/KivyMD/archive/master.zip>

# Run the App

    python noteapp.py

# Structure

# Main functions

Runs the app, loads all other functions, widgets, and the layout (.kv). The logic is divided into key behaviors:

    -UUID generation: Uses uuid.uuid4() to ensure every note has a unique identity for saving and loading.
    -Note Validation: Inside the save logic, it strips whitespace and ensures empty notes aren't clogging the storage.
    -Theme Toggle: A quick switch between Dark and Light modes for user comfort.

And three main components that give the layout and the main engine for the app to run:

    -NoteApp: The core application class that handles the JsonStore.
    -MainScreen: The main UI container that manages the note list and search.
    -NoteEntry: The individual note widget.

# Classes

# NoteApp

    -Initiates the app and starts the JsonStore system (notes_data.json) to store the notes.
    -Loads the .kv layout using Builder.load_string.
    -Begins with the dark theme mode as default.
    -Loads previous notes from storage during the on_start phase.

# MainScreen

    -This is the whole UI.
    -Manages the sidebar buttons for add, delete, and theme.
    -Creates the note_container where all your notes live.
    -Search bar: Serves the function of swiftness. It searches by partial text matching, case insensitive. Just by getting a few key characters, it filters the list to show what you are looking for.

# NoteEntry

    -Creates a single note "card" in the list.
    -Contains the TextInput field and the individual save button.
    -on_touch_down: One of my favorite functions; it prevents accidental selection when trying to save or edit, and allows the option to delete by bulk by clicking the empty space of the note.
    -Auto-expand: The text box expands when you click it (focus) and collapses when you click away to save screen space.

# How it works?

    -Create a note: User clicks "+" to trigger add_note(). A new blank NoteEntry is added to the top of the list.

    -Saving a Note: Click the save icon on the note. save_note() validates the text; if it's not empty, it generates a UUID (if new) and saves to notes_data.json.

    -Selecting Notes: Click on the empty space of a note. on_touch_down() toggles is_selected, changing the border and background to a brighter blue.

    -Deleting: Click the trash icon. delete_selected() loops through the container, finds everything marked "selected," and removes it from both the UI and the JSON file.

    -Searching: Type in the search bar. filter_notes() loops through all notes and sets the height and opacity of non-matching notes to 0.

# Troubleshooting

    -TextInput and MDTextField: The text was overflowing every time the textbox collapsed. I opted to use a standard Kivy TextInput because it handled the minimum_height logic more reliably than the MD version in this specific dev version.

    -Save the notes: Realized that storing empty notes only occupied space. I added logic to check text_content == "" before allowing a save to keep the storage clean.

    -Theme and KV: Had issues with Kivy reading external .kv files twice or not at all. The most practical solution was to leave the KV string inside the .py file; it works every time with no bugs.
