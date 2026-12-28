"""Textual TUI for selectively downloading CTF challenges.

Run with:
    .venv/bin/python -m src.tui

Requires a ``.env`` file (see ``.env.example``) with ``BASE_URL``, ``EMAIL``
and ``PASSWORD``.
"""

from __future__ import annotations

import os
import sys
from typing import Any

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, VerticalScroll
from textual.widgets import (
    Button,
    Checkbox,
    Footer,
    Header,
    Input,
    ProgressBar,
    Static,
)
from textual.worker import get_current_worker

# Ensure the project root is on the path so ``src`` imports work when run as a
# module from the repository root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.session import Session
from src.core.scraper import process_challenge
from src.core.utils import clean_filename, get_challenge_dir

CHALLENGES_JSON = os.path.join(os.getcwd(), "data", "challenges.json")


def challenge_already_downloaded(event: str, section: str, title: str) -> bool:
    """Return True if the challenge's metadata JSON already exists on disk."""
    challenge_dir = get_challenge_dir(event, section, title)
    metadata_path = os.path.join(challenge_dir, f"{clean_filename(title)}.json")
    return os.path.exists(metadata_path)


class ScraperTUI(App[None]):
    """Select challenges to download, showing which are already local."""

    CSS = """
    Screen {
        align: center middle;
    }

    #main {
        width: 95%;
        height: 95%;
        padding: 1 2;
    }

    #header-text {
        text-style: bold;
        color: $accent;
        margin-bottom: 1;
    }

    #hint {
        margin-bottom: 1;
    }

    #search {
        width: 100%;
        margin-bottom: 1;
        height: 3;
    }

    #challenge-list {
        height: 1fr;
        border: solid $primary;
        padding: 1;
        overflow-y: scroll;
    }

    .event-header {
        text-style: bold;
        color: $accent;
        margin-top: 1;
        margin-left: 1;
    }

    .section-header {
        color: $text-muted;
        margin-left: 3;
        margin-top: 1;
    }

    .downloaded {
        color: $success;
        text-style: italic;
    }

    #controls {
        height: 3;
        margin: 1 0;
    }

    #status {
        height: 3;
        color: $warning;
    }

    #progress {
        margin: 1 0;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("d", "download_selected", "Download selected"),
        ("a", "select_all", "Select all"),
        ("n", "select_none", "Select none"),
        ("/", "focus_search", "Focus search"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.session: Session | None = None
        self.rows: list[dict[str, Any]] = []  # {"event","section","challenge","checkbox"}
        self.event_widgets: dict[str, Static] = {}
        self.section_widgets: dict[tuple[str, str], Static] = {}
        self.progress_bar: ProgressBar | None = None
        self.status: Static | None = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Container(id="main"):
            yield Static("sCCraper-IT — Select challenges to download", id="header-text")
            yield Static(
                "Use the checkboxes to pick challenges. Already-downloaded ones "
                "are shown in green and skipped on download.",
                id="hint",
            )
            yield Input(placeholder="Search challenges (fuzzy)…", id="search")
            with VerticalScroll(id="challenge-list"):
                yield Static("Loading…", id="list-placeholder")
            with Horizontal(id="controls"):
                yield Button("Download Selected", id="download", variant="primary")
                yield Button("Select All", id="select-all")
                yield Button("Select None", id="select-none")
            yield Static("Ready.", id="status")
            yield ProgressBar(id="progress", total=100)
        yield Footer()

    def on_mount(self) -> None:
        self.progress_bar = self.query_one("#progress", ProgressBar)
        self.status = self.query_one("#status", Static)
        self.progress_bar.update(total=0, progress=0)
        self.progress_bar.display = False
        self.run_worker(self.load_challenges, thread=True)

    # ------------------------------------------------------------------ data

    def load_challenges(self) -> None:
        """Authenticate, load challenge metadata, and populate the UI."""
        try:
            # Imported lazily so importing this module doesn't require a
            # populated ``.env`` file.
            from src.config import BASE_URL, EMAIL, PASSWORD

            self.session = Session(BASE_URL, EMAIL, PASSWORD)
        except Exception as exc:  # noqa: BLE001
            self.call_from_thread(self.show_error, f"Login failed: {exc}")
            return

        # Load metadata from cache, or fetch from the API.
        if os.path.exists(CHALLENGES_JSON):
            import json

            with open(CHALLENGES_JSON) as f:
                data = json.load(f)
        else:
            from src.core.scraper import fetch_and_save_challenges

            data = fetch_and_save_challenges(self.session)

        events = data.get("events", [])
        self.call_from_thread(self.build_ui, events)

    def build_ui(self, events: list[dict[str, Any]]) -> None:
        """Build the grouped challenge list from the metadata."""
        # build_ui runs on the main thread (scheduled via call_from_thread),
        # so mount directly here without call_from_thread.
        container = self.query_one("#challenge-list", VerticalScroll)
        # Remove the placeholder.
        placeholder = container.query_one("#list-placeholder")
        placeholder.remove()

        self.rows = []
        self.event_widgets = {}
        self.section_widgets = {}
        for event in events:
            event_name = event["name"]
            event_widget = Static(event_name, classes="event-header")
            container.mount(event_widget)
            self.event_widgets[event_name] = event_widget
            for section in event.get("sections", []):
                section_name = section["name"]
                section_widget = Static(section_name, classes="section-header")
                container.mount(section_widget)
                self.section_widgets[(event_name, section_name)] = section_widget
                for challenge in section.get("challenges", []):
                    title = challenge["title"]
                    downloaded = challenge_already_downloaded(
                        event_name, section_name, title
                    )
                    label = f"{'✓ ' if downloaded else ''}{title}"
                    checkbox = Checkbox(
                        label,
                        value=False,
                        classes="downloaded" if downloaded else "",
                        id=f"chk-{len(self.rows)}",
                    )
                    self.rows.append(
                        {
                            "event": event_name,
                            "section": section_name,
                            "challenge": challenge,
                            "checkbox": checkbox,
                            "downloaded": downloaded,
                        }
                    )
                    container.mount(checkbox)

        self.set_status(
            f"Loaded {len(self.rows)} challenges across {len(events)} event(s)."
        )

    @staticmethod
    def fuzzy_matches(query: str, text: str) -> bool:
        """Return True if ``query`` is a subsequence of ``text`` (case-insensitive)."""
        if not query:
            return True
        q = query.lower()
        t = text.lower()
        ti = 0
        for qc in q:
            found = False
            while ti < len(t):
                if t[ti] == qc:
                    ti += 1
                    found = True
                    break
                ti += 1
            if not found:
                return False
        return True

    def filter_challenges(self, query: str) -> None:
        """Show/hide challenges (and their headers) that match the fuzzy query."""
        visible_challenge_indices = set()
        for idx, row in enumerate(self.rows):
            text = f"{row['event']} {row['section']} {row['challenge']['title']}"
            matches = self.fuzzy_matches(query, text)
            row["checkbox"].display = True if matches else False
            if matches:
                visible_challenge_indices.add(idx)

        visible_sections = {
            (self.rows[idx]["event"], self.rows[idx]["section"])
            for idx in visible_challenge_indices
        }
        for (event_name, section_name), widget in self.section_widgets.items():
            widget.display = (
                True if (event_name, section_name) in visible_sections else False
            )

        visible_events = {event_name for event_name, _ in visible_sections}
        for event_name, widget in self.event_widgets.items():
            widget.display = True if event_name in visible_events else False

        count = len(visible_challenge_indices)
        total = len(self.rows)
        if query:
            self.set_status(f"Showing {count} of {total} challenges")
        else:
            self.set_status(
                f"Loaded {total} challenges across {len(self.event_widgets)} event(s)."
            )

    def on_input_changed(self, event: Input.Changed) -> None:
        """Re-filter the challenge list as the user types in the search bar."""
        if event.input.id == "search":
            self.filter_challenges(event.value)

    def action_focus_search(self) -> None:
        """Focus the search input (bound to ``/``)."""
        self.query_one("#search", Input).focus()

    # ------------------------------------------------------------------ actions

    def action_download_selected(self) -> None:
        to_download = [
            row
            for row in self.rows
            if row["checkbox"].value
            and not row["downloaded"]
            and row["checkbox"].display is not False
        ]
        if not to_download:
            already = sum(
                1
                for row in self.rows
                if row["checkbox"].value
                and row["downloaded"]
                and row["checkbox"].display is not False
            )
            self.set_status(
                f"Nothing to download. ({already} selected already local.)"
            )
            return
        self.run_worker(lambda: self.download_all(to_download), thread=True)

    def download_all(self, items: list[dict[str, Any]]) -> None:
        """Download every selected, not-yet-local challenge."""
        worker = get_current_worker()
        self.call_from_thread(
            self._start_progress, len(items), f"Downloading {len(items)} challenge(s)…"
        )

        for index, row in enumerate(items, start=1):
            if worker.is_cancelled:
                break
            challenge = row["challenge"]
            self.call_from_thread(
                self.set_status,
                f"[{index}/{len(items)}] {row['event']} > {row['section']} > {challenge['title']}",
            )
            try:
                process_challenge(
                    self.session,
                    challenge,
                    row["event"],
                    row["section"],
                )
            except Exception as exc:  # noqa: BLE001
                self.call_from_thread(
                    self.set_status,
                    f"Failed {challenge['title']}: {exc}",
                )
            self.call_from_thread(self.progress_bar.advance, 1)

        self.call_from_thread(
            self.set_status,
            f"Finished {len(items)} challenge(s).",
        )
        self.call_from_thread(self.refresh_downloaded_state)
        self.call_from_thread(self._stop_progress)

    def _start_progress(self, total: int, status: str) -> None:
        """Show and reset the progress bar (runs on the main thread)."""
        self.progress_bar.display = True
        self.progress_bar.update(total=total, progress=0)
        self.set_status(status)

    def _stop_progress(self) -> None:
        """Hide the progress bar (runs on the main thread)."""
        self.progress_bar.display = False

    def action_select_all(self) -> None:
        count = 0
        for row in self.rows:
            if row["checkbox"].display is not False:
                row["checkbox"].value = True
                count += 1
        self.set_status(f"Selected {count} visible challenge(s).")

    def action_select_none(self) -> None:
        for row in self.rows:
            row["checkbox"].value = False
        self.set_status("Selection cleared.")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Wire up the Download Selected / Select All / Select None buttons."""
        if event.button.id == "download":
            self.action_download_selected()
        elif event.button.id == "select-all":
            self.action_select_all()
        elif event.button.id == "select-none":
            self.action_select_none()

    # ------------------------------------------------------------------ helpers

    def set_status(self, message: str) -> None:
        if self.status is not None:
            self.status.update(message)

    def show_error(self, message: str) -> None:
        if self.status is not None:
            self.status.update(f"[red]{message}[/red]")

    def refresh_downloaded_state(self) -> None:
        """Re-check which challenges are now on disk and re-render labels."""
        for row in self.rows:
            title = row["challenge"]["title"]
            downloaded = challenge_already_downloaded(
                row["event"], row["section"], title
            )
            row["downloaded"] = downloaded
            row["checkbox"].label = f"{'✓ ' if downloaded else ''}{title}"
            if downloaded:
                row["checkbox"].add_class("downloaded")
            else:
                row["checkbox"].remove_class("downloaded")


if __name__ == "__main__":
    app = ScraperTUI()
    app.run()
