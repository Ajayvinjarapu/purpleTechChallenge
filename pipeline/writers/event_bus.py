import json
import os


class EventBus:

    def __init__(self):

        os.makedirs(
            "outputs",
            exist_ok=True
        )

    def publish(
        self,
        event,
        filename
    ):

        path = f"outputs/{filename}"

        with open(
            path,
            "a"
        ) as f:

            f.write(
                json.dumps(event)
                + "\n"
            )