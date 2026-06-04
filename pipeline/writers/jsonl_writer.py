import json


class JsonlWriter:

    def __init__(self, output_path):

        self.output_path = output_path

    def write(self, event):

        with open(
            self.output_path,
            "a",
            encoding="utf-8"
        ) as f:

            f.write(
                json.dumps(event.to_dict())
            )

            f.write("\n")