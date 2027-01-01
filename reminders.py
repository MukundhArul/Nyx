"""Local-time reminders. The settings list owns the records, including duplicates."""
from datetime import datetime, timedelta

from PyQt6.QtCore import Qt, QDateTime
from PyQt6.QtGui import QShortcut
from PyQt6.QtWidgets import (QDateTimeEdit, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)


def due_at(record):
    return datetime.fromisoformat(record["time"])


def next_time():
    return (datetime.now() + timedelta(minutes=5)).replace(second=0, microsecond=0)


class ReminderManager(QWidget):
    def __init__(self, pet):
        super().__init__()
        self.pet = pet
        self.editing = None
        self.history = []
        self.rows = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.editor = QGroupBox()
        form = QVBoxLayout(self.editor)
        self.message = QLineEdit()
        self.message.setAccessibleName("Reminder message")
        self.message.setPlaceholderText("What should I remind you about?")
        self.message.setStyleSheet("QLineEdit {selection-background-color:#574585; selection-color:white;}")
        self.message.returnPressed.connect(self.submit)
        form.addWidget(self.message)
        line = QHBoxLayout()
        self.when = QDateTimeEdit()
        self.when.setDisplayFormat("dd MMM yyyy   HH:mm")
        self.when.setAccessibleName("Reminder date and time, local time")
        line.addWidget(self.when, 1)
        self.discard = QPushButton("Discard")
        self.discard.clicked.connect(self.reset_editor)
        line.addWidget(self.discard)
        self.save = QPushButton("Add reminder")
        self.save.setObjectName("primary")
        self.save.clicked.connect(self.submit)
        line.addWidget(self.save)
        form.addLayout(line)
        layout.addWidget(self.editor)

        self.upcoming = QGroupBox()
        body = QVBoxLayout(self.upcoming)
        self.list = QTreeWidget()
        self.list.setAccessibleName("Upcoming reminders, earliest first")
        self.list.setRootIsDecorated(False)
        self.list.setHeaderLabels(["Local time", "Message"])
        self.list.setColumnWidth(0, 160)
        self.list.setMinimumHeight(130)
        self.list.setStyleSheet("""
            QTreeWidget {background:#181826; border:2px solid #343449; border-radius:8px;}
            QTreeWidget:focus {border-color:#9fffea;}
            QHeaderView::section {background:#29293d; color:#c6c6e2; border:none; padding:6px;}
            QTreeWidget::item {padding:7px 4px; border-bottom:1px solid #333349;}
            QTreeWidget::item:selected {background:#493971; color:white;}
        """)
        self.list.currentItemChanged.connect(self.update_actions)
        self.list.itemActivated.connect(self.begin_edit)
        body.addWidget(self.list)
        self.empty = QLabel("No upcoming reminders. Add one above.")
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty.setObjectName("hint")
        body.addWidget(self.empty, 1)
        actions = QHBoxLayout()
        self.edit = QPushButton("Edit")
        self.edit.clicked.connect(self.begin_edit)
        self.cancel = QPushButton("Cancel reminder")
        self.cancel.clicked.connect(self.cancel_selected)
        self.undo = QPushButton("Undo")
        self.undo.clicked.connect(self.undo_change)
        for button in (self.edit, self.cancel, self.undo):
            actions.addWidget(button)
        body.addLayout(actions)
        layout.addWidget(self.upcoming, 1)
        self.status = QLabel()
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        self.status.setMinimumHeight(38)
        layout.addWidget(self.status)
        # Keep text-field shortcuts local to the editor.
        for key, handler in (("Delete", self.cancel_selected), ("Ctrl+Z", self.undo_change)):
            shortcut = QShortcut(key, self.list, activated=handler)
            shortcut.setContext(Qt.ShortcutContext.WidgetShortcut)
        self.reset_editor()
        self.refresh()

    @property
    def records(self):
        return self.pet.settings["reminders"]

    def selected(self):
        index = self.list.indexOfTopLevelItem(self.list.currentItem())
        return self.rows[index] if 0 <= index < len(self.rows) else None

    def update_actions(self):
        selected = self.selected() is not None and self.editing is None
        self.edit.setEnabled(selected)
        self.cancel.setEnabled(selected)
        self.undo.setEnabled(bool(self.history) and self.editing is None)
        self.undo.setToolTip("Undo " + self.history[-1][0] if self.history else "No changes to undo")

    def refresh(self, select=None):
        if select is None:
            select = self.selected()
        index = max(0, self.list.indexOfTopLevelItem(self.list.currentItem()))
        self.list.clear()
        self.rows = sorted(self.records, key=due_at)
        for i, record in enumerate(self.rows):
            stamp = due_at(record).strftime("%d %b %Y  %H:%M")
            item = QTreeWidgetItem(self.list, [stamp, record["message"]])
            item.setToolTip(1, record["message"])
            if record is select:
                index = i
        if self.rows:
            self.list.setCurrentItem(self.list.topLevelItem(min(index, len(self.rows) - 1)))
        self.upcoming.setTitle(f"Upcoming ({len(self.rows)})")
        self.empty.setVisible(not self.rows)
        self.list.setVisible(bool(self.rows))
        self.update_actions()

    def reset_editor(self):
        self.editing = None
        self.editor.setTitle("New reminder")
        self.save.setText("Add reminder")
        self.discard.hide()
        self.message.clear()
        self.when.setDateTime(QDateTime(next_time()))
        self.list.setEnabled(True)
        self.status.setText("Select a reminder to edit or cancel it. Undo lasts until you quit Nyx.")
        self.update_actions()

    def showEvent(self, event):
        super().showEvent(event)
        if self.editing is None and not self.message.text() and self.when.dateTime() <= QDateTime.currentDateTime():
            self.when.setDateTime(QDateTime(next_time()))

    def begin_edit(self):
        if not self.edit.isEnabled():
            return
        self.editing = self.selected()
        self.message.setText(self.editing["message"])
        self.when.setDateTime(QDateTime(due_at(self.editing)))
        self.editor.setTitle("Edit reminder")
        self.save.setText("Save changes")
        self.discard.show()
        self.list.setEnabled(False)
        self.status.setText("The original reminder stays scheduled until you save.")
        self.update_actions()
        self.message.setFocus()
        self.message.selectAll()

    def commit(self, text, select=None):
        saved = self.pet.save_and_apply_settings()
        self.refresh(select)
        self.status.setText(text if saved else "Changed in memory only. Check the settings storage warning.")

    def submit(self):
        text = self.message.text().strip()
        when = self.when.dateTime().toPyDateTime().replace(second=0, microsecond=0)
        if not text:
            self.status.setText("Enter a reminder message.")
            self.message.setFocus()
            return
        if when <= datetime.now():
            self.status.setText("Choose a date and time in the future.")
            self.when.setFocus()
            return
        record = self.editing
        if record is None:
            record = {}
            self.records.append(record)
            self.history.append(("addition", record, None))
            result = "Scheduled"
        else:
            self.history.append(("edit", record, record.copy()))
            result = "Updated"
        record.update(message=text, time=when.isoformat())
        self.reset_editor()
        self.commit(f"{result} for {when:%d %b %Y at %H:%M}.", record)

    def remove(self, target):
        # Equal messages at equal times are still independent reminders.
        self.records[:] = [r for r in self.records if r is not target]

    def cancel_selected(self):
        if not self.cancel.isEnabled():
            return
        record = self.selected()
        self.remove(record)
        self.history.append(("cancellation", record, None))
        self.commit("Reminder cancelled. Use Undo to restore it.")
        if not self.rows:
            self.undo.setFocus()

    def undo_change(self):
        if not self.undo.isEnabled():
            return
        action, record, original = self.history.pop()
        if action == "addition":
            self.remove(record)
        elif action == "edit":
            record.update(original)
        else:
            self.records.append(record)
        self.commit(f"Undid {action}.", record)

    def deliver_due(self, now):
        due = sorted((r for r in self.records if due_at(r) <= now), key=due_at)
        if not due:
            return
        fired = {id(r) for r in due}
        self.records[:] = [r for r in self.records if id(r) not in fired]
        self.history[:] = [change for change in self.history if id(change[1]) not in fired]
        self.pet.pending.extend(r["message"] for r in due)
        result = "Reminder queued." if len(due) == 1 else f"{len(due)} reminders queued."
        if id(self.editing) in fired:
            draft = self.message.text(), self.when.dateTime()
            self.reset_editor()
            self.message.setText(draft[0])
            self.when.setDateTime(draft[1])
            result = "The original reminder fired. Your draft can be added as a new reminder."
        self.commit(result)
        self.pet.play_alarm_sound()
