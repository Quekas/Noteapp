import uuid
from kivy.lang import Builder
from kivy.properties import ObjectProperty, StringProperty, BooleanProperty
from kivy.uix.behaviors import ButtonBehavior
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
from kivy.metrics import dp
from kivy.storage.jsonstore import JsonStore

KV = """
<NoteEntry>:
    orientation: 'horizontal'
    size_hint_x: 1
    size_hint_y: None
    height: self.minimum_height
    spacing: dp(10)
    padding: [dp(10), dp(5)]

    canvas.before:
        Color:
            rgba: (0.2, 0.5, 0.8, 0.2) if root.is_selected else (0.12, 0.12, 0.12, 1)
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(12)]
        Color:
            rgba: (0.2, 0.5, 0.8, 1) if root.is_selected else (0.25, 0.25, 0.25, 1)
        Line:
            rounded_rectangle: [self.x, self.y, self.width, self.height, dp(12)]
            width: dp(1.2)

    TextInput:
        id: text_input
        hint_text: "..."
        multiline: True
        size_hint_x: 1.0 
        size_hint_y: None
        height: self.minimum_height if self.focus else 40
        pos_hint: {"center_y": 0.5}
        background_color: (0, 0, 0, 0)
        foreground_color: (1, 1, 1, 1) if app.theme_cls.theme_style == 'Dark' else (0, 0, 0, 1)
        padding: [6, 6]

    MDIconButton:
        icon: "content-save"
        pos_hint: {"center_y": 0.5}
        theme_icon_color: "Custom"
        icon_color: (0.2, 0.5, 0.8, 1)
        opacity: 1 if root.is_selected else 0
        disabled: not root.is_selected
        on_release: root.save_note()


<MainScreen>:
    md_bg_color: self.theme_cls.surfaceColor

    MDBoxLayout:
        orientation: 'vertical'

        MDBoxLayout:
            size_hint_y: None
            height: dp(72)
            padding: [dp(12), dp(8)]

            MDTextField:
                id: search_field
                mode: "outlined"
                on_text: root.filter_notes(self.text)

                MDTextFieldLeadingIcon:
                    icon: "magnify"
                    theme_icon_color: "Custom"
                    icon_color: (0.2, 0.5, 0.8, 1)

                MDTextFieldHintText:
                    text: "Search notes"
                    text_color_normal: (0.6, 0.6, 0.6, 1)

        MDBoxLayout:
            orientation: 'horizontal'

            ScrollView:
                MDBoxLayout:
                    id: note_container
                    orientation: 'vertical'
                    padding: dp(15)
                    spacing: dp(15)
                    size_hint_y: None
                    height: self.minimum_height

            MDBoxLayout:
                orientation: 'vertical'
                size_hint_x: None
                width: dp(64)
                spacing: dp(15)
                padding: [0, dp(20)]
                md_bg_color: self.theme_cls.surfaceContainerHighColor

                MDIconButton:
                    icon: "plus"
                    style: "filled"
                    on_release: root.add_note()

                MDIconButton:
                    icon: "delete"
                    style: "tonal"
                    on_release: root.delete_selected()

                MDIconButton:
                    icon: "theme-light-dark"
                    on_release: root.toggle_theme()

                Widget:
                    size_hint_y: 1
"""

class NoteEntry(MDBoxLayout):
    text_input = ObjectProperty()
    note_id = StringProperty(None)
    is_selected = BooleanProperty(False)

    def on_kv_post(self, base_widget):
        self.text_input = self.ids.text_input

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            
            # loop through children to see if we clicked a button
            for child in self.children:
                if isinstance(child, ButtonBehavior):
                    if child.collide_point(*touch.pos):
                        return super().on_touch_down(touch)

            # checking if we clicked the text box specifically
            if self.text_input:
                if self.text_input.collide_point(*touch.pos):
                    return super().on_touch_down(touch)

            # if we didn't click a button or text, toggle selection
            self.is_selected = not self.is_selected
            return True
        
        return super().on_touch_down(touch)

    def save_note(self):
        # strip removes spaces from start and end
        text_content = self.text_input.text.strip()
        
        if text_content == "":
            MDApp.get_running_app().show_snackbar("Cannot save empty note")
        else:
            # create a new ID if this is a new note
            if not self.note_id:
                self.note_id = str(uuid.uuid4())

            # saving to the json store
            app = MDApp.get_running_app()
            app.store.put(self.note_id, text=text_content)
            app.show_snackbar("Note saved")

    def delete(self):
        app = MDApp.get_running_app()
        # checking if the note exists in the file before deleting
        if self.note_id:
            if app.store.exists(self.note_id):
                app.store.delete(self.note_id)
        
        if self.parent:
            self.parent.remove_widget(self)


class MainScreen(MDScreen):

    def load_notes(self):
        store = MDApp.get_running_app().store
        # loop through all keys in the json file
        for key in store.keys():
            data = store.get(key)
            # create the note object and add it to the screen
            new_note = NoteEntry(note_id=key)
            new_note.text_input.text = data.get("text", "")
            self.ids.note_container.add_widget(new_note)

    def filter_notes(self, query):
        search_text = query.lower().strip()
        
        # iterates over each note in the container
        for note in self.ids.note_container.children:
            current_text = note.text_input.text.lower()
            
            # check if query is inside the text or if query is empty
            if search_text in current_text:
                note.opacity = 1
                note.disabled = False
                note.height = note.minimum_height
            else:
                # hide the note if it doesn't match
                note.opacity = 0
                note.disabled = True
                note.height = 0
                note.is_selected = False

    def add_note(self):
        # adds a blank note to the top 
        note = NoteEntry()
        self.ids.note_container.add_widget(note, index=0)

    def delete_selected(self):
        # find which notes are selected
        notes_to_delete = []
        for note in self.ids.note_container.children:
            if note.is_selected:
                notes_to_delete.append(note)
        
        if len(notes_to_delete) == 0:
            MDApp.get_running_app().show_snackbar("Select notes to delete")
        else:
            for note in notes_to_delete:
                note.delete()
            
            # show how many were deleted
            count = len(notes_to_delete)
            MDApp.get_running_app().show_snackbar(f"Deleted {count} note(s)")

    def toggle_theme(self):
        app = MDApp.get_running_app()
        if app.theme_cls.theme_style == "Dark":
            app.theme_cls.theme_style = "Light"
        else:
            app.theme_cls.theme_style = "Dark"


class NoteApp(MDApp):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.store = JsonStore("notes_data.json")

    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Skyblue"
        Builder.load_string(KV)
        return MainScreen()

    def on_start(self):
        self.root.load_notes()

    def show_snackbar(self, message):
        # helper function to show messages
        snack = MDSnackbar(
            MDSnackbarText(text=message),
            y=dp(24),
            pos_hint={"center_x": 0.5},
            size_hint_x=0.9,
            duration=1.5,
        )
        snack.open()


if __name__ == "__main__":
    NoteApp().run()