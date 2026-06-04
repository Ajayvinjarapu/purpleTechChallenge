from pipeline.writers.jsonl_writer import JsonlWriter


class EventBus:

    def __init__(self):

        self.writer = JsonlWriter(
            "outputs/events.jsonl"
        )

    def publish(self, event):

        self.writer.write(event)