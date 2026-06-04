class QueueDetector:

    def __init__(self):

        self.queue_members = {}

    def update(
        self,
        track_id,
        x,
        y
    ):

        self.queue_members[
            track_id
        ] = (x, y)

    def count(self):

        return len(
            self.queue_members
        )